#!/bin/bash
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload > /tmp/youmind-backend.log 2>&1 &
echo "Backend started"
