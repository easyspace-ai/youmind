from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.api.auth import get_current_user
from app.core.database import get_db
from app.models.models import User, Project, Message
from app.models.schemas import MessageCreate, MessageResponse, MessageUpdate

router = APIRouter()

@router.get("/{project_id}/messages", response_model=List[MessageResponse])
async def list_messages(
    project_id: str,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List messages in a project"""
    # Verify ownership
    project = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    result = await db.execute(
        select(Message)
        .where(Message.project_id == project_id)
        .order_by(Message.created_at.asc())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()

@router.post("/{project_id}/messages", response_model=MessageResponse)
async def create_message(
    project_id: str,
    message_data: MessageCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a message in a project"""
    project = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")
    
    message = Message(
        project_id=project_id,
        role="user",
        **message_data.model_dump()
    )
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message

@router.patch("/{project_id}/messages/{message_id}", response_model=MessageResponse)
async def update_message(
    project_id: str,
    message_id: str,
    message_data: MessageUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a message"""
    project = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    result = await db.execute(select(Message).where(Message.id == message_id, Message.project_id == project_id))
    message = result.scalar_one_or_none()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    if message_data.content is not None:
        message.content = message_data.content
        
    await db.commit()
    await db.refresh(message)
    return message

@router.delete("/{project_id}/messages/{message_id}")
async def delete_message(
    project_id: str,
    message_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a message"""
    project = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    result = await db.execute(select(Message).where(Message.id == message_id, Message.project_id == project_id))
    message = result.scalar_one_or_none()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
        
    await db.delete(message)
    await db.commit()
    return {"message": "Message deleted"}
