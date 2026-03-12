#!/bin/bash

echo "🚀 Starting YouMind Backend Server..."

# 设置环境变量
export PORT=8080
export DATABASE_URL=./youbind.db
export ENVIRONMENT=development

# 进入项目目录
cd "$(dirname "$0")"

# 下载依赖
echo "📦 Installing dependencies..."
go mod tidy

# 创建上传目录
mkdir -p uploads

# 启动服务器
echo "🔥 Starting server on port $PORT..."
go run cmd/server/main.go
