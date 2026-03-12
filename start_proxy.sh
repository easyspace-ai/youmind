#!/bin/bash
source /root/.openclaw/workspace/youmind-project/backend/venv/bin/activate
pip install httpx
uvicorn proxy:app --host 0.0.0.0 --port 40001
