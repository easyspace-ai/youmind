"""AI Service - 业务逻辑封装"""
import logging
from typing import Optional, Dict, Any, AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ai_base_client import ai_base_client
from app.services.ai.errors import AIError, AITimeoutError, AIConnectionError
from app.services.ai.token_counter import TokenCounter
from app.services.ai.stream_parser import StreamParser
from app.utils.logger import get_logger, log_info, log_error, log_exception

logger = get_logger(__name__)


class AIService:
    """
    AI 服务层
    
    封装 AI Base API 调用，提供：
    - 统一的错误处理
    - Token 估算
    - 日志记录
    - 流式响应解析
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def chat(
        self,
        user_id: str,
        message: str,
        mode: str = "chat",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        发送聊天请求并获取响应
        
        Args:
            user_id: 用户 ID
            message: 消息内容
            mode: 模式 (chat, agent, ask, query)
            context: 日志上下文
            
        Returns:
            包含以下字段的字典：
            - response_text: 响应文本
            - prompt_tokens: Prompt token 数
            - completion_tokens: Completion token 数
            - raw_response: 原始 API 响应
        """
        log_ctx = context or {}
        log_info(logger, "开始 AI 聊天", {**log_ctx, "message_len": len(message), "mode": mode})
        
        try:
            # 估算 prompt tokens
            prompt_tokens = TokenCounter.estimate_tokens(message)
            log_info(logger, "估算 Prompt Tokens", {**log_ctx, "prompt_tokens": prompt_tokens})
            
            # 调用 AI API
            raw_response = await ai_base_client.chat(user_id, message, mode=mode)
            log_info(logger, "AI 响应成功", {**log_ctx, "response_type": type(raw_response).__name__})
            
            # 解析响应
            parsed = StreamParser.parse_chunk(str(raw_response))
            response_text = parsed.get('value', '') if parsed else ''
            
            # 估算 completion tokens
            completion_tokens = TokenCounter.estimate_tokens(response_text)
            
            result = {
                "response_text": response_text,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "raw_response": raw_response
            }
            
            log_info(logger, "AI 聊天完成", {
                **log_ctx,
                "response_len": len(response_text),
                "total_tokens": prompt_tokens + completion_tokens
            })
            
            return result
            
        except Exception as e:
            log_exception(logger, "AI 聊天失败", {**log_ctx, "error": str(e)})
            
            # 转换为结构化异常
            error_str = str(e)
            if "超时" in error_str or "timeout" in error_str.lower():
                raise AITimeoutError(context={**log_ctx, "original_error": error_str})
            elif "连接" in error_str or "connect" in error_str.lower():
                raise AIConnectionError(context={**log_ctx, "original_error": error_str})
            else:
                raise AIError(message=f"AI error: {error_str}", context=log_ctx)
    
    async def chat_stream(
        self,
        user_id: str,
        message: str,
        mode: str = "chat",
        context: Optional[Dict[str, Any]] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        流式聊天请求
        
        Yields:
            事件字典：
            - {type: "content", value: "..."}
            - {type: "status", value: "..."}
            - {type: "error", value: "..."}
        """
        log_ctx = context or {}
        log_info(logger, "开始 AI 流式聊天", {**log_ctx, "message_len": len(message), "mode": mode})
        
        event_count = 0
        full_response = ""
        
        try:
            async for chunk in ai_base_client.stream_chat(user_id, message, mode=mode):
                if not chunk:
                    continue
                
                # 解析 chunk
                evt = StreamParser.parse_chunk(chunk)
                if evt:
                    event_count += 1
                    
                    if evt["type"] == "content":
                        full_response += evt["value"]
                    
                    yield evt
            
            log_info(logger, "流式聊天完成", {
                **log_ctx,
                "event_count": event_count,
                "response_len": len(full_response)
            })
            
        except Exception as e:
            log_exception(logger, "流式聊天失败", {**log_ctx, "error": str(e)})
            
            # Yield 错误事件
            error_str = str(e)
            if "超时" in error_str or "timeout" in error_str.lower():
                yield {"type": "error", "value": "AI 响应超时（超过 120 秒），请稍后重试"}
            elif "连接" in error_str or "connect" in error_str.lower():
                yield {"type": "error", "value": "AI 服务连接失败，请稍后重试"}
            else:
                yield {"type": "error", "value": f"AI 错误：{error_str}"}


# 便捷函数
def create_ai_service(db: AsyncSession) -> AIService:
    """创建 AI Service 实例"""
    return AIService(db)
