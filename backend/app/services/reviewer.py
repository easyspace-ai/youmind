"""Reviewer Service to automatically review and refine AI responses"""
from app.services.ai_service import ai_service


class ReviewerService:
    """Review and refine AI text output"""

    async def review_content(self, original_text: str, user_prompt: str, user_id: str) -> str:
        """Review the AI output against the user's prompt (via AI Base)."""
        message = f"User Intent: {user_prompt}\n\nOriginal Text: {original_text}"
        return await ai_service.chat(user_id=user_id, message=message)


reviewer_service = ReviewerService()
