"""
YouMind 反向代理
- /api/* /health  → 后端 8000
- 其他           → 前端 40002
- 正确处理流式响应（streaming），不缓冲
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, Response
import httpx

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 这两个 header 冲突，转发时必须删掉由 FastAPI 重新生成
HOP_BY_HOP = {
    "content-length", "transfer-encoding", "connection",
    "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "upgrade",
}

api_client = httpx.AsyncClient(base_url="http://127.0.0.1:8000", timeout=None)
fe_client  = httpx.AsyncClient(base_url="http://127.0.0.1:40002", timeout=60.0)


def clean_headers(headers: dict) -> dict:
    """去掉 hop-by-hop 头，避免 content-length + chunked 冲突"""
    return {k: v for k, v in headers.items() if k.lower() not in HOP_BY_HOP}


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
async def proxy(request: Request, path: str):
    url = httpx.URL(path=request.url.path, query=request.url.query.encode("utf-8"))

    req_headers = dict(request.headers)
    req_headers.pop("host", None)
    content = await request.body()

    is_api = request.url.path.startswith("/api") or request.url.path == "/health"
    client = api_client if is_api else fe_client

    # 流式接口（/api/chat/stream）单独处理
    if request.url.path.endswith("/stream"):
        async def stream_gen():
            async with client.stream(
                method=request.method,
                url=url,
                headers=req_headers,
                content=content,
                timeout=None,
            ) as res:
                async for chunk in res.aiter_bytes():
                    yield chunk

        return StreamingResponse(
            stream_gen(),
            media_type="text/plain; charset=utf-8",
        )

    # 普通请求：直接转发，去掉冲突头
    res = await client.request(
        method=request.method,
        url=url,
        headers=req_headers,
        content=content,
        timeout=130.0,
    )

    resp_headers = clean_headers(dict(res.headers))

    return Response(
        status_code=res.status_code,
        headers=resp_headers,
        content=res.content,
    )
