#!/bin/bash

# YouMind 项目停止脚本

echo "🛑 停止 YouMind 项目..."

# 停止前端
pkill -f "vite" && echo "✅ 前端服务已停止"

# 停止后端
pkill -f "uvicorn" && echo "✅ 后端服务已停止"

echo ""
echo "所有服务已停止"