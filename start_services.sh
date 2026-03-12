#!/bin/bash
# YouMind 服务启动脚本

cd /root/.openclaw/workspace/youmind-project

echo "🚀 启动 YouMind 服务..."

# 创建日志目录
mkdir -p logs

# 1. 启动后端 FastAPI (端口 8000)
echo "📦 启动后端服务 (端口 8000)..."
cd backend
nohup venv/bin/python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "   ✅ 后端已启动 (PID: $BACKEND_PID)"
cd ..

# 等待后端启动
sleep 3

# 2. 启动代理 (端口 40001)
echo "🔄 启动代理服务 (端口 40001)..."
nohup backend/venv/bin/python -m uvicorn proxy:app --host 0.0.0.0 --port 40001 > logs/proxy.log 2>&1 &
PROXY_PID=$!
echo "   ✅ 代理已启动 (PID: $PROXY_PID)"

# 等待代理启动
sleep 2

# 3. 启动前端 Vite Preview (端口 40002)
echo "🎨 启动前端服务 (端口 40002)..."
cd frontend
nohup npx vite preview --host 0.0.0.0 --port 40002 > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   ✅ 前端已启动 (PID: $FRONTEND_PID)"
cd ..

# 等待所有服务启动
sleep 5

# 验证服务
echo ""
echo "🔍 验证服务状态..."

# 检查后端
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "   ✅ 后端 API (8000): 正常"
else
    echo "   ❌ 后端 API (8000): 失败"
fi

# 检查代理
if curl -s http://localhost:40001/health > /dev/null 2>&1; then
    echo "   ✅ 代理服务 (40001): 正常"
else
    echo "   ⚠️  代理服务 (40001): 未响应 (可能不需要独立健康检查)"
fi

# 检查前端
if curl -s http://localhost:40002 > /dev/null 2>&1; then
    echo "   ✅ 前端页面 (40002): 正常"
else
    echo "   ❌ 前端页面 (40002): 失败"
fi

echo ""
echo "📊 服务进程:"
ps aux | grep -E "(uvicorn|vite)" | grep -v grep | awk '{print "   PID:", $2, "-", $11, $12}'

echo ""
echo "📝 日志文件:"
echo "   - 后端：logs/backend.log"
echo "   - 代理：logs/proxy.log"
echo "   - 前端：logs/frontend.log"

echo ""
echo "🌐 访问地址:"
echo "   - API 文档：http://43.134.234.4:8000/docs"
echo "   - 前端页面：http://43.134.234.4:40002"
echo ""
echo "✅ 所有服务启动完成！"
