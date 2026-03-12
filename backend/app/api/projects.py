"""Project API routes"""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.api.auth import get_current_user
from app.models.models import User
from typing import List
from app.core.database import get_db
from app.models.models import Project, Message, Resource
from app.models.schemas import (
    ProjectCreate, ProjectUpdate, ProjectResponse,
    MessageCreate, MessageResponse, MessageUpdate,
    ResourceCreate, ResourceResponse, ResourceUpdate
)

from fastapi import UploadFile, File
from app.services.ai_base_client import ai_base_client

router = APIRouter(prefix="/projects", tags=["projects"])


# ============ Project endpoints ============
@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    status: str = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all projects"""
    query = select(Project).where(Project.user_id == current_user.id).order_by(Project.updated_at.desc())
    
    if status:
        query = query.where(Project.status == status)
    
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a project by ID"""
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.user_id == current_user.id)
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return project


@router.post("", response_model=ProjectResponse)
async def create_project(
    project_data: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new project"""
    project = Project(**project_data.model_dump(), user_id=current_user.id)
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    project_data: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a project"""
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.user_id == current_user.id)
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    for key, value in project_data.model_dump(exclude_unset=True).items():
        setattr(project, key, value)
    
    await db.commit()
    await db.refresh(project)
    return project


@router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a project"""
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.user_id == current_user.id)
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    await db.delete(project)
    await db.commit()
    return {"message": "Project deleted"}


# ============ Message endpoints ============
@router.get("/{project_id}/messages", response_model=List[MessageResponse])
async def list_messages(
    project_id: str,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List messages in a project"""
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
    # Check project exists
    project = await db.execute(
        select(Project).where(Project.id == project_id, Project.user_id == current_user.id)
    )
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
    db: AsyncSession = Depends(get_db)
):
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
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Message).where(Message.id == message_id, Message.project_id == project_id))
    message = result.scalar_one_or_none()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
        
    await db.delete(message)
    await db.commit()
    return {"message": "Message deleted"}

# ============ Resource endpoints ============
@router.get("/{project_id}/resources", response_model=List[ResourceResponse])
async def list_resources(
    project_id: str,
    resource_type: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List resources in a project"""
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
    """Create a resource in a project and upload to AI Base if applicable"""
    # Check project exists
    project = await db.execute(
        select(Project).where(Project.id == project_id, Project.user_id == current_user.id)
    )
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    content_str = resource_data.content or ""
    
    if resource_data.type == "link" and resource_data.url:
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                res = await client.get(resource_data.url)
                if res.status_code == 200:
                    from readability import Document
                    doc = Document(res.text)
                    clean_html = doc.summary()
                    title = doc.title()
                    # Fix image links if needed or just convert html to markdown
                    content_str = markdownify.markdownify(clean_html)
                    # prepend title
                    content_str = f"# {title}\n\n" + content_str

                    resource_data.name = title if title else resource_data.name
                    resource_data.content = content_str[:2000] # store preview in DB
        except Exception as e:
            print(f"Failed to fetch linked URL: {e}")

    # Upload to AI Base for notes and links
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
    """Delete a resource"""
    result = await db.execute(
        select(Resource).where(
            Resource.id == resource_id,
            Resource.project_id == project_id
        )
    )
    resource = result.scalar_one_or_none()
    
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    
    await db.delete(resource)
    await db.commit()
    return {"message": "Resource deleted"}
# ============ File Upload endpoints ============
@router.post("/{project_id}/upload", response_model=ResourceResponse)
async def upload_file(
    project_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload a file to a project (via AI Base)"""
    # MIME Type Validation
    ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt", ".md", ".jpg", ".jpeg", ".png"}
    ALLOWED_MIMETYPES = {
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
        "text/markdown",
        "image/jpeg",
        "image/png"
    }
    
    import os
    _, ext = os.path.splitext(file.filename)
    if ext.lower() not in ALLOWED_EXTENSIONS or file.content_type not in ALLOWED_MIMETYPES:
        raise HTTPException(status_code=400, detail="不支持上传的文件格式")

    # Check if project exists
    result = await db.execute(select(Project).where(Project.id == project_id, Project.user_id == current_user.id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Upload to AI Base (user-level isolation)
    file_bytes = await file.read()
    try:
        await ai_base_client.upload_document(current_user.id, file.filename, file_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")

    # Create resource record in database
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
