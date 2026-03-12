# YouMind Backend

YouMind Clone 后端服务 - AI 角色管理系统

## 🚀 快速开始

### 安装依赖

```bash
go mod tidy
```

### 启动服务

```bash
# 使用脚本
./start.sh

# 或直接运行
go run cmd/server/main.go
```

### 环境变量

```bash
PORT=8080                    # 服务端口
DATABASE_URL=./youbind.db    # 数据库路径
ENVIRONMENT=development      # 运行环境
```

## 📡 API 接口

### 健康检查
```bash
GET /health
```

### 项目管理
```bash
POST   /api/v1/projects          # 创建项目
GET    /api/v1/projects          # 获取项目列表
GET    /api/v1/projects/:id      # 获取项目详情
PUT    /api/v1/projects/:id      # 更新项目
DELETE /api/v1/projects/:id      # 删除项目
```

### 技能管理
```bash
POST   /api/v1/skills            # 创建技能
GET    /api/v1/skills            # 获取技能列表
GET    /api/v1/skills/:id        # 获取技能详情
PUT    /api/v1/skills/:id        # 更新技能
DELETE /api/v1/skills/:id        # 删除技能
```

### 会话管理
```bash
POST   /api/v1/sessions                # 创建会话
GET    /api/v1/sessions?project_id=xxx # 获取会话列表
GET    /api/v1/sessions/:id            # 获取会话详情
GET    /api/v1/sessions/:id/messages   # 获取消息历史
POST   /api/v1/sessions/:id/messages   # 发送消息
```

### 知识库
```bash
POST   /api/v1/knowledge         # 上传文档
GET    /api/v1/knowledge?project_id=xxx  # 获取文档列表
DELETE /api/v1/knowledge/:id     # 删除文档
```

## 🧪 测试 API

### 创建项目
```bash
curl -X POST http://localhost:8080/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{"name":"测试项目","description":"这是一个测试项目","icon":"🚀"}'
```

### 创建技能
```bash
curl -X POST http://localhost:8080/api/v1/skills \
  -H "Content-Type: application/json" \
  -d '{"name":"深度研究","description":"深度研究技能","icon":"🔍","is_public":true}'
```

### 创建会话
```bash
curl -X POST http://localhost:8080/api/v1/sessions \
  -H "Content-Type: application/json" \
  -d '{"project_id":"项目 ID","title":"新会话","skill_id":"技能 ID"}'
```

### 发送消息
```bash
curl -X POST http://localhost:8080/api/v1/sessions/会话 ID/messages \
  -H "Content-Type: application/json" \
  -d '{"role":"user","content":"你好！"}'
```

## 📁 项目结构

```
backend/
├── cmd/
│   └── server/
│       └── main.go              # 入口文件
├── internal/
│   ├── handler/                 # HTTP 处理器
│   ├── model/                   # 数据模型
│   ├── middleware/              # 中间件
│   └── config/                  # 配置
├── uploads/                     # 上传文件
├── go.mod
├── go.sum
└── start.sh                     # 启动脚本
```

## 🛠️ 技术栈

- **Go** 1.21+
- **Gin** - Web 框架
- **GORM** - ORM 库
- **SQLite** - 数据库（开发环境）
- **CORS** - 跨域支持

## 📝 注意事项

1. 开发环境使用 SQLite，生产环境建议使用 PostgreSQL
2. 文件上传到 `./uploads` 目录
3. 数据库文件默认在 `./youbind.db`
4. API 支持跨域请求

---

**版本**: v1.0.0  
**状态**: 开发中
