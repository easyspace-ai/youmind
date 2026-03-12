"""Skill API routes"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Skill
from app.api.auth import get_current_user, User
from app.models.schemas import SkillCreate, SkillUpdate, SkillResponse

router = APIRouter(prefix="/skills", tags=["skills"])


@router.get("", response_model=List[SkillResponse])
async def list_skills(
    category: str = None,
    installed: bool = None,
    personal: bool = None,
    recommended: bool = None,
    search: str = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """List skills with filters"""
    query = select(Skill)
    
    if category:
        query = query.where(Skill.category == category)
    if installed is not None:
        query = query.where(Skill.is_installed == installed)
    if personal is not None:
        query = query.where(Skill.is_personal == personal)
    if recommended is not None:
        query = query.where(Skill.is_recommended == recommended)
    if search:
        query = query.where(
            Skill.name.ilike(f"%{search}%") | 
            Skill.description.ilike(f"%{search}%")
        )
    
    query = query.offset(skip).limit(limit).order_by(Skill.users_count.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/installed", response_model=List[SkillResponse])
async def list_installed_skills(
    db: AsyncSession = Depends(get_db)
):
    """List installed skills"""
    result = await db.execute(
        select(Skill).where(Skill.is_installed == True)
    )
    return result.scalars().all()


@router.get("/recommended", response_model=List[SkillResponse])
async def list_recommended_skills(
    limit: int = 4,
    db: AsyncSession = Depends(get_db)
):
    """List recommended skills"""
    result = await db.execute(
        select(Skill)
        .where(Skill.is_recommended == True)
        .order_by(Skill.rating.desc())
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{skill_id}", response_model=SkillResponse)
async def get_skill(
    skill_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get a skill by ID"""
    result = await db.execute(
        select(Skill).where(Skill.id == skill_id)
    )
    skill = result.scalar_one_or_none()
    
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    return skill


@router.post("", response_model=SkillResponse)
async def create_skill(
    skill_data: SkillCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new skill"""
    skill = Skill(**skill_data.model_dump())
    db.add(skill)
    await db.commit()
    await db.refresh(skill)
    return skill


@router.patch("/{skill_id}", response_model=SkillResponse)
async def update_skill(
    skill_id: str,
    skill_data: SkillUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a skill"""
    result = await db.execute(
        select(Skill).where(Skill.id == skill_id)
    )
    skill = result.scalar_one_or_none()
    
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    for key, value in skill_data.model_dump(exclude_unset=True).items():
        setattr(skill, key, value)
    
    await db.commit()
    await db.refresh(skill)
    return skill


@router.post("/{skill_id}/install")
async def install_skill(
    skill_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Install a skill"""
    result = await db.execute(
        select(Skill).where(Skill.id == skill_id)
    )
    skill = result.scalar_one_or_none()
    
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    skill.is_installed = True
    skill.users_count += 1
    await db.commit()
    return {"message": "Skill installed", "skill": skill.to_dict()}


@router.post("/{skill_id}/uninstall")
async def uninstall_skill(
    skill_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Uninstall a skill"""
    result = await db.execute(
        select(Skill).where(Skill.id == skill_id)
    )
    skill = result.scalar_one_or_none()
    
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    skill.is_installed = False
    if skill.users_count > 0:
        skill.users_count -= 1
    await db.commit()
    return {"message": "Skill uninstalled", "skill": skill.to_dict()}


@router.delete("/{skill_id}")
async def delete_skill(
    skill_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Delete a skill"""
    result = await db.execute(
        select(Skill).where(Skill.id == skill_id)
    )
    skill = result.scalar_one_or_none()
    
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    await db.delete(skill)
    await db.commit()
    return {"message": "Skill deleted"}