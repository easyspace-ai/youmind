"""Models API - proxy OpenRouter model list with caching"""
from fastapi import APIRouter
import httpx
import time
from app.core.config import settings

router = APIRouter(prefix="/models", tags=["models"])

# Cache: { data, timestamp }
_cache = {"data": None, "ts": 0}
CACHE_TTL = 3600  # 1 hour


@router.get("")
async def list_models():
    """Return available OpenRouter models (cached 1h)"""
    now = time.time()
    if _cache["data"] and now - _cache["ts"] < CACHE_TTL:
        return _cache["data"]

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(
                "https://openrouter.ai/api/v1/models",
                headers={"Authorization": f"Bearer {settings.openrouter_api_key}"},
            )
            resp.raise_for_status()
            raw = resp.json()

        # Slim down: only keep fields the frontend needs
        models = []
        for m in raw.get("data", []):
            mid = m.get("id", "")
            # Filter: skip very niche / moderation models
            if "/auto" in mid or "moderation" in mid:
                continue
            models.append({
                "id": mid,
                "name": m.get("name", mid),
                "context_length": m.get("context_length"),
                "pricing": {
                    "prompt": m.get("pricing", {}).get("prompt", "0"),
                    "completion": m.get("pricing", {}).get("completion", "0"),
                },
            })

        # Sort: free first, then by name
        def sort_key(m):
            p = float(m["pricing"]["prompt"] or "0")
            return (0 if p == 0 else 1, m["name"].lower())

        models.sort(key=sort_key)

        result = {"models": models, "default_model": settings.default_model}
        _cache["data"] = result
        _cache["ts"] = now
        return result

    except Exception as e:
        # If cache exists but expired, still return it
        if _cache["data"]:
            return _cache["data"]
        return {"models": [], "default_model": settings.default_model, "error": str(e)}
