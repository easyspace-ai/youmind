"""Pydantic schemas for API"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ============ Project Schemas ============
class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    cover_image: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    cover_image: Optional[str] = None
    status: Optional[str] = None


class ProjectResponse(ProjectBase):
    id: str
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============ Message Schemas ============
class MessageBase(BaseModel):
    content: str
    skill_id: Optional[str] = None
    attachments: Optional[dict] = None


class MessageCreate(MessageBase):
    pass


class MessageResponse(MessageBase):
    id: str
    project_id: str
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============ Resource Schemas ============
class ResourceBase(BaseModel):
    type: str  # document, link, note
    name: str
    content: Optional[str] = None
    url: Optional[str] = None
    size: Optional[str] = None


class ResourceCreate(ResourceBase):
    pass


class ResourceResponse(ResourceBase):
    id: str
    project_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============ Skill Schemas ============
class SkillBase(BaseModel):
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None
    category: str = "other"
    tags: Optional[List[str]] = None
    system_prompt: Optional[str] = None


class SkillCreate(SkillBase):
    pass


class SkillUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    system_prompt: Optional[str] = None
    is_installed: Optional[bool] = None
    is_personal: Optional[bool] = None


class SkillResponse(SkillBase):
    id: str
    author: Optional[str] = None
    users_count: int = 0
    rating: float = 0.0
    is_installed: bool = False
    is_personal: bool = False
    is_recommended: bool = False
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============ Chat Schemas ============
class ChatRequest(BaseModel):
    message: str
    project_id: Optional[str] = None
    skill_id: Optional[str] = None
    attachments: Optional[List[dict]] = None
    model: Optional[str] = None
    mode: Optional[str] = "chat"


class ChatResponse(BaseModel):
    message: str
    project_id: str
    role: str = "assistant"

# ============ Auth Schemas ============
class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    subscription_plan: str = "free"
    credits_balance: int = 100
    credits_used: int = 0
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserBalanceResponse(BaseModel):
    """用户余额响应"""
    balance: int
    used: int
    plan: str
    estimated_cny: float


class TransactionResponse(BaseModel):
    """交易流水响应"""
    id: str
    amount: int
    reason: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    model_id: Optional[str] = None
    created_at: datetime


class UsageResponse(BaseModel):
    """消费记录响应"""
    total_credits_used: int
    total_prompt_tokens: int
    total_completion_tokens: int
    total_tokens: int
    transactions: list

class Token(BaseModel):
    access_token: str
    token_type: str

class MessageUpdate(BaseModel):
    content: str

class ResourceUpdate(BaseModel):
    name: Optional[str] = None
    content: Optional[str] = None
    url: Optional[str] = None
