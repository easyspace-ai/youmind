"""Database models"""
from datetime import datetime
from sqlalchemy import String, Text, DateTime, Boolean, ForeignKey, JSON, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
import uuid
from app.core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class Project(Base):
    """Project model"""
    __tablename__ = "projects"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cover_image: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active, archived
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    messages: Mapped[List["Message"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    resources: Mapped[List["Resource"]] = relationship(back_populates="project", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "cover_image": self.cover_image,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Message(Base):
    """Chat message model"""
    __tablename__ = "messages"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id"), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user, assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    skill_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    attachments: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project: Mapped["Project"] = relationship(back_populates="messages")
    
    def to_dict(self):
        return {
            "id": self.id,
            "project_id": self.project_id,
            "role": self.role,
            "content": self.content,
            "skill_id": self.skill_id,
            "attachments": self.attachments,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Resource(Base):
    """Project resource model"""
    __tablename__ = "resources"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # document, link, note
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    size: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project: Mapped["Project"] = relationship(back_populates="resources")
    
    def to_dict(self):
        return {
            "id": self.id,
            "project_id": self.project_id,
            "type": self.type,
            "name": self.name,
            "content": self.content,
            "url": self.url,
            "size": self.size,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Skill(Base):
    """Skill model"""
    __tablename__ = "skills"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    icon: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    category: Mapped[str] = mapped_column(String(50), default="other")  # learn, write, image, slides, web, other
    author: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    users_count: Mapped[int] = mapped_column(default=0)
    rating: Mapped[float] = mapped_column(default=0.0)
    tags: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    system_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_installed: Mapped[bool] = mapped_column(default=False)
    is_personal: Mapped[bool] = mapped_column(default=False)
    is_recommended: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "category": self.category,
            "author": self.author,
            "users_count": self.users_count,
            "rating": self.rating,
            "tags": self.tags or [],
            "is_installed": self.is_installed,
            "is_personal": self.is_personal,
            "is_recommended": self.is_recommended,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

class User(Base):
    """用户表"""
    __tablename__ = "users"
    id = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = mapped_column(String(50), unique=True, index=True, nullable=False)
    email = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password = mapped_column(String(255), nullable=False)
    
    # 计费与订阅字段
    subscription_plan = mapped_column(String(20), default="free")  # free, pro, max
    credits_balance = mapped_column(Integer, default=1000)  # 新用户默认 1000 积分 (¥10)
    credits_used = mapped_column(Integer, default=0)
    
    created_at = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

class Transaction(Base):
    """用户积分交易流水表 - 支持详细 token 消耗记录"""
    __tablename__ = "transactions"
    id = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    amount = mapped_column(Integer, nullable=False)  # 正数(充值), 负数(消耗)
    reason = mapped_column(String(255), nullable=False)  # "chat_generation", "recharge", "monthly_grant"
    
    # Token 消耗详情 (用于 AI 调用)
    prompt_tokens = mapped_column(Integer, nullable=True)      # 输入 token 数
    completion_tokens = mapped_column(Integer, nullable=True)  # 输出 token 数
    model_id = mapped_column(String(100), nullable=True)       # 模型 ID: "qwen/qwen3.5-plus-02-15"
    
    # 关联信息
    project_id = mapped_column(String(36), nullable=True)      # 关联项目
    message_id = mapped_column(String(36), nullable=True)      # 关联消息
    
    created_at = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "amount": self.amount,
            "reason": self.reason,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "model_id": self.model_id,
            "project_id": self.project_id,
            "message_id": self.message_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

