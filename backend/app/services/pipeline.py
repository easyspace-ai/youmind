"""Pipeline Service for multi-step AI processing"""
from typing import List, Dict
from app.services.ai_service import ai_service


class PipelineManager:
    """Manages AI task pipelines"""

    async def execute_task(self, task: str, user_id: str, context: List[Dict[str, str]] = None) -> str:
        """Execute a general pipeline task via AI Base."""
        return await ai_service.chat(user_id=user_id, message=task)


pipeline_manager = PipelineManager()
