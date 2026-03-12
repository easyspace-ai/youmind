"""AI Base client wrapper - User Isolation model."""
from __future__ import annotations

from typing import AsyncGenerator, Optional
import httpx

AI_BASE_URL = "http://127.0.0.1:3001/api"
AI_BASE_API_KEY = "sk-WaUmgZsMxgeHOpp8SJxK1rmVQxiwfiDJ"


class AIBaseClient:
    """Async client for AI Base with user-level workspace isolation."""

    def __init__(self, base_url: str = AI_BASE_URL, api_key: str = AI_BASE_API_KEY):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    @staticmethod
    def user_slug(user_id: str) -> str:
        """Generate workspace slug from user_id: user_{sanitized_id}"""
        return f"user_{user_id.replace('-', '')}"[:20].lower()

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def get_workspace(self, slug: str) -> Optional[dict]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(
                f"{self.base_url}/v1/workspace/{slug}",
                headers=self._headers(),
            )
            if resp.status_code != 200:
                return None
            data = resp.json()
            ws_list = data.get("workspace") or []
            if ws_list:
                return ws_list[0] if isinstance(ws_list, list) else ws_list
            return None

    async def ensure_workspace(
        self,
        user_id: str,
        chat_model: str = "openai/gpt-4o-mini",
        chat_provider: str = "openrouter",
    ) -> dict:
        slug = self.user_slug(user_id)
        existing = await self.get_workspace(slug)
        if existing:
            return existing
        payload = {
            "name": f"{slug}",
            "slug": slug,
            "chatModel": chat_model,
            "chatProvider": chat_provider,
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{self.base_url}/v1/workspace/new",
                headers=self._headers(),
                json=payload,
            )
            if resp.status_code != 200:
                raise Exception(f"AI Base error: {resp.text}")
            data = resp.json()
            if data.get("workspace"):
                return data["workspace"]
            raise Exception(data.get("error") or data.get("message") or "Unknown AI Base error")

    async def upload_document(self, user_id: str, filename: str, file_bytes: bytes) -> dict:
        slug = self.user_slug(user_id)
        await self.ensure_workspace(user_id)
        headers = {"Authorization": f"Bearer {self.api_key}"}
        files = {"file": (filename, file_bytes)}
        data = {"addToWorkspaces": slug}
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{self.base_url}/v1/document/upload",
                headers=headers,
                files=files,
                data=data,
            )
            if resp.status_code != 200:
                raise Exception(f"AI Base upload error: {resp.text}")
            return resp.json()

    async def update_embeddings(self, user_id: str, adds: list = None, deletes: list = None) -> dict:
        slug = self.user_slug(user_id)
        payload = {}
        if adds:
            payload["adds"] = adds
        if deletes:
            payload["deletes"] = deletes
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{self.base_url}/v1/workspace/{slug}/update-embeddings",
                headers=self._headers(),
                json=payload if payload else None,
            )
        return resp.json()

    async def chat(self, user_id: str, message: str, mode: str = "chat") -> dict:
        slug = self.user_slug(user_id)
        await self.ensure_workspace(user_id)
        
        # 对于 AnythingLLM 的机制，开启代理搜索需要在消息开头带上 @agent 
        final_mode = mode
        if mode == "agent":
            message = f"@agent {message}"
            final_mode = "chat"
            
        if final_mode not in ["chat", "query"]:
            final_mode = "chat"

        payload = {"message": message, "mode": final_mode}
        # 超时与 AI Base (AnythingLLM→OpenRouter) 保持一致：连接5s，读取120s
        timeout = httpx.Timeout(connect=5.0, read=120.0, write=10.0, pool=5.0)
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(
                    f"{self.base_url}/v1/workspace/{slug}/chat",
                    headers=self._headers(),
                    json=payload,
                )
                if resp.status_code != 200:
                    raise Exception(f"AI Base chat error: {resp.text}")
                return resp.json()
        except httpx.ReadTimeout:
            raise Exception("AI 响应超时（超过120秒），请稍后重试")
        except httpx.ConnectTimeout:
            raise Exception("AI 服务连接超时，请稍后重试")

    async def stream_chat(self, user_id: str, message: str, mode: str = "chat") -> AsyncGenerator[str, None]:
        slug = self.user_slug(user_id)
        await self.ensure_workspace(user_id)

        # 对于 AnythingLLM 的机制，开启代理搜索需要在消息开头带上 @agent 
        final_mode = mode
        if mode == "agent":
            message = f"@agent {message}"
            final_mode = "chat"
            
        if final_mode not in ["chat", "query"]:
            final_mode = "chat"

        payload = {"message": message, "mode": final_mode}
        # 超时与 AI Base (AnythingLLM→OpenRouter) 保持一致：连接5s，读取120s
        timeout = httpx.Timeout(connect=5.0, read=120.0, write=10.0, pool=5.0)
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/v1/workspace/{slug}/stream-chat",
                    headers=self._headers(),
                    json=payload,
                ) as resp:
                    if resp.status_code != 200:
                        raise Exception(f"AI Base stream error: {await resp.aread()}")
                    async for line in resp.aiter_lines():
                        if not line:
                            continue
                        if line.startswith("data:"):
                            data_str = line[5:].strip()
                        else:
                            data_str = line.strip()
                        if data_str == "[DONE]":
                            break
                        yield data_str
        except httpx.ReadTimeout:
            raise Exception("AI 响应超时（超过120秒），请稍后重试")
        except httpx.ConnectTimeout:
            raise Exception("AI 服务连接超时，请稍后重试")
        except httpx.ConnectError:
            raise Exception("AI 服务不可用，请联系管理员")


ai_base_client = AIBaseClient()
