#!/bin/bash
echo "🚀 启动 YouMind 项目..."
cd /root/.openclaw/workspace/youmind-project || exit 1

# 停止可能残留的进程
pkill -f "uvicorn main:app" || true
pkill -f "uvicorn proxy:app" || true
pkill -f "vite preview --host 0.0.0.0 --port 40002" || true

# 1. 启动后端 (port 8000)
cd backend
source venv/bin/activate
nohup uvicorn main:app --host 0.0.0.0 --port 8000 --reload > ../backend.log 2>&1 &
echo "启动后端中... PID: $!"
cd ..

# 2. 启动代理 (port 40001)
source backend/venv/bin/activate
nohup uvicorn proxy:app --host 0.0.0.0 --port 40001 > proxy.log 2>&1 &
echo "启动代理中... PID: $!"

# 3. 启动前端 (port 40002)
cd frontend
nohup npm run preview > ../frontend.log 2>&1 &
echo "启动前端预览中... PID: $!"
cd ..

echo "🔥 启动脚本执行完成。可在 backend.log、proxy.log、frontend.log 查看日志"