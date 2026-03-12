"""Chat API 数据模型"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class ChatRequest(BaseModel):
    """聊天请求"""
    message: str = Field(..., description="用户消息内容")
    project_id: Optional[str] = Field(None, description="项目 ID，为空则创建新项目")
    skill_id: Optional[str] = Field(None, description="技能 ID")
    mode: str = Field(default="chat", description="模式：chat, agent, ask, query")
    model: Optional[str] = Field(None, description="模型 ID")
    attachments: Optional[List[Dict[str, Any]]] = Field(None, description="附件列表")


class MessageResponse(BaseModel):
    """消息响应"""
    id: str  # UUID 字符串
    project_id: str  # UUID 字符串
    role: str
    content: str
    skill_id: Optional[str] = None  # UUID 字符串
    attachments: Optional[List[Dict[str, Any]]] = None
    
    class Config:
        from_attributes = True


class StreamEvent(BaseModel):
    """流式事件"""
    type: str = Field(..., description="事件类型：content, status, status_clear, error")
    value: str = Field(..., description="事件值")
