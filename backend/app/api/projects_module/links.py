from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid
import httpx
import markdownify

from app.api.auth import get_current_user
from app.core.database import get_db
from app.models.models import User, Project, Resource
from app.models.schemas import ResourceCreate, ResourceResponse, ResourceUpdate
from app.services.ai_base_client import ai_base_client

router = APIRouter()

@router.get("/{project_id}/resources", response_model=List[ResourceResponse])
async def list_resources(
    project_id: str,
    resource_type: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List resources (links/documents/notes) in a project"""
    # Check project exists and ownership
    project_result = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    query = select(Resource).where(Resource.project_id == project_id)
    if resource_type:
        query = query.where(Resource.type == resource_type)
    
    result = await db.execute(query.order_by(Resource.created_at.desc()))
    return result.scalars().all()


@router.post("/{project_id}/resources", response_model=ResourceResponse)
async def create_resource(
    project_id: str,
    resource_data: ResourceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a resource (like a Link or Note) in a project and optionally scrape URL"""
    project = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    content_str = resource_data.content or ""
    
    # If it's a URL link, attempt to crawl and summarize (Scraping logic)
    if resource_data.type == "link" and getattr(resource_data, 'url', None):
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                res = await client.get(resource_data.url)
                if res.status_code == 200:
                    try:
                        from readability import Document
                        doc = Document(res.text)
                        clean_html = doc.summary()
                        title = doc.title()
                        content_str = markdownify.markdownify(clean_html)
                        content_str = f"# {title}\n\n" + content_str
                        resource_data.name = title if title else resource_data.name
                        resource_data.content = content_str[:4000] # store partial preview
                    except Exception:
                        pass
        except Exception as e:
            print(f"Failed to fetch linked URL: {e}")

    # Upload to AI Base indexing (Optional)
    if resource_data.type in ["note", "link"] and content_str:
        file_name = f"{resource_data.type}_{uuid.uuid4().hex[:8]}.txt"
        file_bytes = content_str.encode('utf-8')
        try:
            await ai_base_client.upload_document(current_user.id, file_name, file_bytes)
        except Exception as e:
            print(f"Failed to upload {resource_data.type} to AI Base: {e}")

    resource = Resource(
        project_id=project_id,
        **resource_data.model_dump()
    )
    db.add(resource)
    await db.commit()
    await db.refresh(resource)
    return resource


@router.patch("/{project_id}/resources/{resource_id}", response_model=ResourceResponse)
async def update_resource(
    project_id: str,
    resource_id: str,
    resource_data: ResourceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a link/resource"""
    project = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    result = await db.execute(select(Resource).where(Resource.id == resource_id, Resource.project_id == project_id))
    resource = result.scalar_one_or_none()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
        
    update_data = resource_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(resource, key, value)
        
    await db.commit()
    await db.refresh(resource)
    return resource


@router.delete("/{project_id}/resources/{resource_id}")
async def delete_resource(
    project_id: str,
    resource_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a link/resource"""
    project = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    result = await db.execute(select(Resource).where(Resource.id == resource_id, Resource.project_id == project_id))
    resource = result.scalar_one_or_none()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    
    await db.delete(resource)
    await db.commit()
    return {"message": "Resource deleted"}

# Include file upload for completeness of resources API
from fastapi import UploadFile, File
import os
@router.post("/{project_id}/upload", response_model=ResourceResponse)
async def upload_file(
    project_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload a file to a project (via AI Base)"""
    ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt", ".md", ".csv", ".jpg", ".png"}
    _, ext = os.path.splitext(file.filename)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="不支持上传的文件格式")

    project = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    file_bytes = await file.read()
    try:
        await ai_base_client.upload_document(current_user.id, file.filename, file_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")

    resource = Resource(
        project_id=project_id,
        type="document",
        name=file.filename,
        url=None,
        size=str(len(file_bytes)) if file_bytes is not None else None
    )
    db.add(resource)
    await db.commit()
    await db.refresh(resource)
    return resource
