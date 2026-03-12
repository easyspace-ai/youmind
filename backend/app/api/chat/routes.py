"""Chat API 路由 - 模块化重构版"""
import json
import logging
from typing import Optional, AsyncGenerator
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.auth import get_current_user
from app.models.models import User, Project, Message, Skill
from app.core.database import get_db, async_session
from app.api.chat.schemas import ChatRequest, MessageResponse, StreamEvent
from app.services.ai_base_client import ai_base_client
from app.services.token_billing import TokenBillingService
from app.services.ai.errors import (
    AIError, AITimeoutError, AIConnectionError, 
    AIStreamError, AIBillingError
)
from app.services.ai.token_counter import TokenCounter
from app.services.ai.stream_parser import StreamParser
from app.utils.logger import get_logger, log_info, log_error, log_exception

# 初始化 logger
logger = get_logger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

# 默认模型 ID
DEFAULT_MODEL = "qwen/qwen3.5-plus-02-15"


def _estimate_tokens(text: str) -> int:
    """估算文本的 token 数（兼容旧代码）"""
    return TokenCounter.estimate_tokens(text)


@router.post("", response_model=MessageResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send a chat message and get AI response (with token billing)
    
    完整的错误处理和日志记录
    """
    request_id = f"user_{current_user.id}_req_{id(request)}"
    log_context = {
        "request_id": request_id,
        "user_id": current_user.id,
        "message_len": len(request.message),
        "mode": request.mode,
        "model": request.model or DEFAULT_MODEL
    }
    
    log_info(logger, "收到聊天请求", log_context)
    
    # 检查积分余额
    if current_user.credits_balance < 1:
        log_warning = logger.warning
        log_warning("用户积分不足", {**log_context, "balance": current_user.credits_balance})
        raise HTTPException(
            status_code=402,
            detail="积分不足，请充值后继续使用。"
        )
    
    try:
        # Get or create project
        project_id = request.project_id
        if not project_id:
            project = Project(name="新对话", user_id=current_user.id)
            db.add(project)
            await db.commit()
            await db.refresh(project)
            project_id = project.id
            log_info(logger, "创建新项目", {**log_context, "project_id": project_id})
        else:
            result = await db.execute(
                select(Project).where(Project.id == project_id)
            )
            project = result.scalar_one_or_none()
            if not project:
                log_error(logger, "项目不存在", {**log_context, "project_id": project_id})
                raise HTTPException(status_code=404, detail="Project not found")

        # Save user message
        user_message = Message(
            project_id=project_id,
            role="user",
            content=request.message,
            skill_id=request.skill_id,
            attachments=request.attachments
        )
        db.add(user_message)
        await db.commit()
        log_info(logger, "保存用户消息", {**log_context, "message_id": user_message.id})

        # Fetch Skill prompt if selected
        final_message = request.message
        if request.skill_id:
            skill_res = await db.execute(select(Skill).where(Skill.id == request.skill_id))
            skill = skill_res.scalar_one_or_none()
            if skill:
                system_instruction = f"【系统提示：请扮演以下角色并执行对应技能：{skill.name}。\n详细设定和指令：{skill.description}】\n\n"
                final_message = system_instruction + request.message
                log_info(logger, "应用技能", {**log_context, "skill_id": request.skill_id, "skill_name": skill.name})

        # 估算 prompt tokens
        prompt_tokens = TokenCounter.estimate_tokens(final_message)
        log_info(logger, "估算 Prompt Tokens", {**log_context, "prompt_tokens": prompt_tokens})

        # Get AI response
        try:
            log_info(logger, "调用 AI Base API", {**log_context})
            ai_response = await ai_base_client.chat(
                current_user.id,
                final_message,
                mode=request.mode
            )
            log_info(logger, "AI 响应成功", {**log_context, "response_len": len(str(ai_response))})
        except Exception as e:
            log_exception(logger, "AI API 调用失败", {**log_context, "error": str(e)})
            if "超时" in str(e):
                raise AITimeoutError(context={**log_context, "original_error": str(e)})
            elif "连接" in str(e):
                raise AIConnectionError(context={**log_context, "original_error": str(e)})
            else:
                raise AIError(message=f"AI error: {str(e)}", context=log_context)

        # 解析响应
        try:
            extracted = StreamParser.parse_chunk(str(ai_response))
            response_text = extracted.get('value', '') if extracted else ''
            
            # 如果解析失败，尝试直接提取
            if not response_text and isinstance(ai_response, dict):
                response_text = ai_response.get('textResponse', '') or ai_response.get('response', '') or ai_response.get('content', '')
            
            if not response_text:
                log_warning = logger.warning
                log_warning("AI 返回空响应", log_context)
                response_text = "抱歉，未能生成有效响应。"
            
            log_info(logger, "解析 AI 响应", {**log_context, "response_text_len": len(response_text)})
        except Exception as parse_error:
            log_error(logger, "响应解析失败", {**log_context, "error": str(parse_error)})
            response_text = "抱歉，响应解析失败。"

        # 估算 completion tokens
        completion_tokens = TokenCounter.estimate_tokens(response_text)
        model_id = request.model or DEFAULT_MODEL

        # Save AI response
        assistant_message = Message(
            project_id=project_id,
            role="assistant",
            content=response_text,
            skill_id=request.skill_id
        )
        db.add(assistant_message)
        await db.commit()
        await db.refresh(assistant_message)
        log_info(logger, "保存 AI 响应", {**log_context, "message_id": assistant_message.id})

        # 使用 Token 计费服务扣除积分
        billing = TokenBillingService(db)
        try:
            result = await billing.deduct_tokens(
                user_id=current_user.id,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                model_id=model_id,
                reason="chat_generation",
                project_id=project_id,
                message_id=assistant_message.id,
            )
            if not result["success"]:
                log_error(logger, "计费失败", {**log_context, "error": result.get('error')})
            else:
                log_info(logger, "计费成功", {
                    **log_context,
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": prompt_tokens + completion_tokens
                })
        except Exception as e:
            log_exception(logger, "计费异常", {**log_context, "error": str(e)})
            raise AIBillingError(context={**log_context, "original_error": str(e)})

        return assistant_message
        
    except AIError as e:
        # 结构化 AI 异常
        log_error(logger, f"AI 错误：{e.error_code}", {**log_context, "ai_error": e.to_dict()})
        raise HTTPException(
            status_code=500,
            detail=e.message,
            headers={"X-Error-Code": e.error_code}
        )
    except HTTPException:
        # 已经处理过的 HTTP 异常，直接抛出
        raise
    except Exception as e:
        # 未预期的异常
        log_exception(logger, "未预期的错误", {**log_context, "error": str(e)})
        raise HTTPException(
            status_code=500,
            detail=f"服务器内部错误：{str(e)}"
        )


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send a chat message and stream AI response (with token billing)
    
    流式响应，支持实时推送
    """
    request_id = f"user_{current_user.id}_stream_{id(request)}"
    log_context = {
        "request_id": request_id,
        "user_id": current_user.id,
        "message_len": len(request.message),
        "mode": request.mode,
        "model": request.model or DEFAULT_MODEL
    }
    
    log_info(logger, "收到流式聊天请求", log_context)
    
    # 检查积分余额
    if current_user.credits_balance < 1:
        log_warning = logger.warning
        log_warning("用户积分不足", {**log_context, "balance": current_user.credits_balance})
        raise HTTPException(
            status_code=402,
            detail="积分不足，请充值后继续使用。"
        )
    
    # Get or create project
    project_id = request.project_id
    if not project_id:
        project = Project(name="新对话", user_id=current_user.id)
        db.add(project)
        await db.commit()
        await db.refresh(project)
        project_id = project.id
        log_info(logger, "创建新项目", {**log_context, "project_id": project_id})

    # Save user message
    user_message = Message(
        project_id=project_id,
        role="user",
        content=request.message,
        skill_id=request.skill_id,
        attachments=request.attachments
    )
    db.add(user_message)
    await db.commit()
    log_info(logger, "保存用户消息", {**log_context, "message_id": user_message.id})

    # Fetch Skill prompt if selected
    final_message = request.message
    if request.skill_id:
        skill_res = await db.execute(select(Skill).where(Skill.id == request.skill_id))
        skill = skill_res.scalar_one_or_none()
        if skill:
            system_instruction = f"【系统提示：请扮演以下角色并执行对应技能：{skill.name}。\n详细设定和指令：{skill.description}】\n\n"
            final_message = system_instruction + request.message
            log_info(logger, "应用技能", {**log_context, "skill_id": request.skill_id, "skill_name": skill.name})

    user_id = current_user.id
    prompt_tokens_estimate = TokenCounter.estimate_tokens(final_message)
    model_id = request.model or DEFAULT_MODEL
    
    async def generate() -> AsyncGenerator[str, None]:
        """生成流式响应"""
        full_response = ""
        event_count = 0
        stream_start_time = None
        
        try:
            log_info(logger, "开始 AI 流式请求", log_context)
            
            async for chunk in ai_base_client.stream_chat(
                current_user.id,
                final_message,
                mode=request.mode
            ):
                if stream_start_time is None:
                    stream_start_time = __import__('time').time()
                
                if not chunk:
                    continue
                    
                # 解析 chunk
                try:
                    payload = json.loads(chunk)
                    evt = StreamParser.parse_chunk(chunk)
                except json.JSONDecodeError as e:
                    # 尝试清理烂掉的 JSON
                    sanitized = StreamParser.sanitize_malformed_json(chunk)
                    if sanitized:
                        evt = {"type": "content", "value": sanitized}
                        log_warning = logger.warning
                        log_warning("清理了 malformed JSON", {**log_context, "chunk_preview": chunk[:100]})
                    else:
                        log_error(logger, "JSON 解析失败", {**log_context, "error": str(e), "chunk": chunk[:200]})
                        continue
                else:
                    evt = StreamParser.parse_chunk(json.dumps(payload)) if isinstance(payload, dict) else None
                
                if evt:
                    event_count += 1
                    if evt["type"] == "content":
                        full_response += evt["value"]
                    
                    # 发送事件
                    yield f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"

            stream_duration = __import__('time').time() - stream_start_time if stream_start_time else 0
            log_info(logger, "流式响应完成", {
                **log_context,
                "duration_s": round(stream_duration, 2),
                "event_count": event_count,
                "response_len": len(full_response)
            })

            # Save complete response and bill
            async with async_session() as session:
                assistant_message = Message(
                    project_id=project_id,
                    role="assistant",
                    content=full_response,
                    skill_id=request.skill_id
                )
                session.add(assistant_message)
                await session.commit()
                await session.refresh(assistant_message)
                log_info(logger, "保存完整响应", {**log_context, "message_id": assistant_message.id})
                
                # 计费
                completion_tokens = TokenCounter.estimate_tokens(full_response)
                billing = TokenBillingService(session)
                try:
                    await billing.deduct_tokens(
                        user_id=user_id,
                        prompt_tokens=prompt_tokens_estimate,
                        completion_tokens=completion_tokens,
                        model_id=model_id,
                        reason="chat_generation_stream",
                        project_id=project_id,
                        message_id=assistant_message.id,
                    )
                    log_info(logger, "流式计费成功", {
                        **log_context,
                        "prompt_tokens": prompt_tokens_estimate,
                        "completion_tokens": completion_tokens
                    })
                except Exception as e:
                    log_exception(logger, "流式计费失败", {**log_context, "error": str(e)})
                    
        except AITimeoutError as e:
            log_error(logger, "流式响应超时", {**log_context, "error": e.message})
            yield f"data: {json.dumps({'type':'error','value':'AI 响应超时（超过 120 秒），请稍后重试'}, ensure_ascii=False)}\n\n"
        except AIConnectionError as e:
            log_error(logger, "流式连接失败", {**log_context, "error": e.message})
            yield f"data: {json.dumps({'type':'error','value':'AI 服务连接失败，请稍后重试'}, ensure_ascii=False)}\n\n"
        except AIStreamError as e:
            log_error(logger, "流式响应错误", {**log_context, "error": e.message})
            yield f"data: {json.dumps({'type':'error','value':f'流式响应错误：{e.message}'}, ensure_ascii=False)}\n\n"
        except Exception as e:
            log_exception(logger, "流式生成异常", {**log_context, "error": str(e)})
            yield f"data: {json.dumps({'type':'error','value':'抱歉，生成过程中出现错误。'}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
