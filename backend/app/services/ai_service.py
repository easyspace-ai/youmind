"""AI Service - AI Base integration (User Isolation)"""
from typing import Optional, AsyncGenerator
from app.services.ai_base_client import ai_base_client


class AIService:
    """AI service using AI Base API with user-level workspace isolation."""

    async def chat(
        self,
        user_id: str,
        message: str,
        mode: str = "chat",
        **_: Optional[object],
    ) -> str:
        """Send a chat message and get response from AI Base."""
        data = await ai_base_client.chat(user_id, message, mode=mode)
        if "textResponse" in data:
            return data["textResponse"]
        if "error" in data:
            raise Exception(data["error"])
        return data.get("response") or ""

    async def chat_stream(
        self,
        user_id: str,
        message: str,
        mode: str = "chat",
        **_: Optional[object],
    ) -> AsyncGenerator[str, None]:
        """Stream chat response from AI Base."""
        async for chunk in ai_base_client.stream_chat(user_id, message, mode=mode):
            if chunk:
                yield chunk


# Global instance
ai_service = AIService()
