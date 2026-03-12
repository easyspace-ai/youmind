"""
User API - 用户余额和消费记录接口
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.api.auth import get_current_user
from app.models.models import User
from app.core.database import get_db
from app.services.token_billing import TokenBillingService, get_model_pricing_list


router = APIRouter(prefix="/user", tags=["user"])


@router.get("/balance")
async def get_balance(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取用户余额信息
    
    Returns:
        {
            "balance": 100,          # 当前积分余额
            "used": 50,              # 累计消耗积分
            "plan": "free",          # 订阅计划
            "estimated_cny": 1.0,    # 估算人民币价值
        }
    """
    return {
        "balance": current_user.credits_balance,
        "used": current_user.credits_used,
        "plan": current_user.subscription_plan,
        "estimated_cny": round(current_user.credits_balance / 100, 2),
    }


@router.get("/usage")
async def get_usage(
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取用户消费记录
    
    Returns:
        {
            "total_credits_used": 150,
            "total_prompt_tokens": 10000,
            "total_completion_tokens": 5000,
            "total_tokens": 15000,
            "transactions": [...]
        }
    """
    billing = TokenBillingService(db)
    return await billing.get_user_usage(current_user.id, limit)


@router.get("/pricing")
async def get_model_pricing():
    """
    获取所有模型定价信息
    
    Returns:
        [
            {
                "model_id": "qwen/qwen3.5-plus-02-15",
                "model_name": "Qwen3.5 Plus",
                "provider": "qwen",
                "prompt_price_per_million": 0.4,
                "completion_price_per_million": 2.4,
                "context_length": 1000000
            },
            ...
        ]
    """
    return get_model_pricing_list()


@router.get("/estimate")
async def estimate_cost(
    prompt_tokens: int = Query(..., ge=0),
    completion_tokens: int = Query(..., ge=0),
    model_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    预估 token 消耗积分
    
    Args:
        prompt_tokens: 输入 token 数
        completion_tokens: 输出 token 数
        model_id: 模型 ID
    
    Returns:
        {
            "model_id": "qwen/qwen3.5-plus-02-15",
            "model_name": "Qwen3.5 Plus",
            "prompt_tokens": 1000,
            "completion_tokens": 500,
            "estimated_credits": 12,
            "estimated_cny": 0.12
        }
    """
    billing = TokenBillingService(db)
    return await billing.estimate_cost(prompt_tokens, completion_tokens, model_id)


@router.post("/recharge")
async def recharge_credits(
    amount: int = Query(..., ge=1),
    reason: str = Query("manual_recharge"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    充值积分 (管理员功能，生产环境需要权限控制)
    
    Args:
        amount: 充值积分数量
        reason: 充值原因
    """
    from app.models.models import Transaction
    from sqlalchemy import update
    
    # 增加余额
    stmt = (
        update(User)
        .where(User.id == current_user.id)
        .values(credits_balance=User.credits_balance + amount)
    )
    await db.execute(stmt)
    
    # 记录流水
    transaction = Transaction(
        user_id=current_user.id,
        amount=amount,
        reason=reason,
    )
    db.add(transaction)
    await db.commit()
    
    # 刷新用户信息
    await db.refresh(current_user)
    
    return {
        "success": True,
        "credits_added": amount,
        "balance_after": current_user.credits_balance,
    }
