"""Global Search API routes"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.models.models import Project, Skill
from app.api.auth import get_current_user
from app.models.models import User


router = APIRouter(prefix="/search", tags=["search"])


# ============ Search Response Schemas ============
class ProjectSearchResult(BaseModel):
    """Project search result item"""
    id: str
    name: str
    description: Optional[str] = None
    status: str = "active"
    
    class Config:
        from_attributes = True


class SkillSearchResult(BaseModel):
    """Skill search result item"""
    id: str
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None
    category: str = "other"
    
    class Config:
        from_attributes = True


class DocumentSearchResult(BaseModel):
    """Document search result item - placeholder for future vector search"""
    id: str
    name: str
    content_preview: Optional[str] = None
    project_id: Optional[str] = None
    

class SearchResponse(BaseModel):
    """Global search response"""
    projects: List[ProjectSearchResult] = []
    skills: List[SkillSearchResult] = []
    documents: List[DocumentSearchResult] = []  # TODO: 未来接入 AI Base 文档内容向量搜索


# ============ Search Endpoints ============
@router.get("", response_model=SearchResponse)
async def global_search(
    q: str = Query(..., min_length=1, description="Search keyword"),
    limit: int = Query(10, ge=1, le=50, description="Max results per category"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Global search endpoint.
    Searches across projects and skills using LIKE pattern matching.
    
    TODO: Future integration with AI Base vector search for document content.
    """
    search_pattern = f"%{q}%"
    
    # Search Projects - match name or description
    projects_query = select(Project).where(
        Project.user_id == current_user.id,
        or_(
            Project.name.ilike(search_pattern),
            Project.description.ilike(search_pattern)
        )
    ).order_by(Project.updated_at.desc()).limit(limit)
    
    projects_result = await db.execute(projects_query)
    projects = projects_result.scalars().all()
    
    # Search Skills - match name or description
    skills_query = select(Skill).where(
        or_(
            Skill.name.ilike(search_pattern),
            Skill.description.ilike(search_pattern)
        )
    ).order_by(Skill.users_count.desc()).limit(limit)
    
    skills_result = await db.execute(skills_query)
    skills = skills_result.scalars().all()
    
    # TODO: 未来接入 AI Base 文档内容向量搜索
    # documents = await search_documents_with_vector(q, limit)
    documents = []
    
    return SearchResponse(
        projects=[ProjectSearchResult(
            id=p.id,
            name=p.name,
            description=p.description,
            status=p.status
        ) for p in projects],
        skills=[SkillSearchResult(
            id=s.id,
            name=s.name,
            description=s.description,
            icon=s.icon,
            category=s.category
        ) for s in skills],
        documents=documents
    )