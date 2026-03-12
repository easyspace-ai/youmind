# YouMind 技术架构

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        用户界面                              │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐          │
│  │  主页   │ │  项目   │ │  技能   │ │  设置   │          │
│  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘          │
│       │           │           │           │                │
│  ┌────┴───────────┴───────────┴───────────┴────┐          │
│  │              React + TypeScript              │          │
│  │              Zustand (状态管理)               │          │
│  └────────────────────┬────────────────────────┘          │
└───────────────────────┼───────────────────────────────────┘
                        │ HTTP/WebSocket
┌───────────────────────┼───────────────────────────────────┐
│                       ▼                                    │
│  ┌─────────────────────────────────────────────────────┐  │
│  │              FastAPI (Python)                        │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐               │  │
│  │  │ 项目API │ │ 技能API │ │ 聊天API │               │  │
│  │  └────┬────┘ └────┬────┘ └────┬────┘               │  │
│  │       │           │           │                     │  │
│  │  ┌────┴───────────┴───────────┴────┐               │  │
│  │  │         SQLAlchemy ORM           │               │  │
│  │  └────────────────┬─────────────────┘               │  │
│  └───────────────────┼─────────────────────────────────┘  │
│                      │                                    │
│  ┌───────────────────┼─────────────────────────────────┐  │
│  │                   ▼                                  │  │
│  │    ┌──────────────┐      ┌──────────────┐           │  │
│  │    │   SQLite     │      │ OpenRouter   │           │  │
│  │    │   数据库     │      │  Gemini 3.1  │           │  │
│  │    └──────────────┘      └──────────────┘           │  │
│  │                   后端服务                            │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## 📦 技术选型

### 前端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| React | 18 | UI 框架 |
| TypeScript | 5.0+ | 类型安全 |
| Vite | 5.4 | 构建工具 |
| Tailwind CSS | 3.4 | 样式框架 |
| Zustand | 4.5 | 状态管理 |
| React Router | 6 | 路由管理 |
| Lucide React | - | 图标库 |

### 后端技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 编程语言 |
| FastAPI | 0.109 | Web 框架 |
| SQLAlchemy | 2.0 | ORM |
| SQLite | 3 | 数据库 |
| OpenRouter | - | AI API |
| Pydantic | 2.5 | 数据验证 |

## 🗄️ 数据模型

### Project (项目)
```
id: string          # 唯一标识
name: string        # 项目名称
description: text   # 项目描述
status: string      # 状态 (active/archived)
created_at: datetime
updated_at: datetime
```

### Message (消息)
```
id: string
project_id: string  # 关联项目
role: string        # user/assistant
content: text       # 消息内容
skill_id: string    # 使用的技能
created_at: datetime
```

### Resource (资源)
```
id: string
project_id: string
type: string        # document/link/note
name: string
content: text
created_at: datetime
```

### Skill (技能)
```
id: string
name: string
description: text
icon: string
category: string
is_installed: boolean
is_personal: boolean
users_count: integer
rating: float
```

## 🔌 API 设计

### RESTful API

```
GET    /api/projects          # 获取项目列表
POST   /api/projects          # 创建项目
GET    /api/projects/:id      # 获取项目详情
PATCH  /api/projects/:id      # 更新项目
DELETE /api/projects/:id      # 删除项目

GET    /api/skills            # 获取技能列表
POST   /api/skills/:id/install # 安装技能
POST   /api/skills/:id/uninstall # 卸载技能

POST   /api/chat              # 发送聊天消息
POST   /api/chat/stream       # 流式聊天
```

### WebSocket (未来)

```
ws://localhost:8000/ws/chat   # 实时聊天
```

## 🔐 安全设计

### 当前
- CORS 配置
- 输入验证 (Pydantic)

### 未来
- 用户认证 (JWT)
- 权限控制
- 数据加密
- API 限流

## 📈 性能优化

### 前端
- 代码分割
- 懒加载
- 缓存策略

### 后端
- 数据库索引
- 连接池
- 异步处理

## 🚀 部署架构

### 开发环境
```
Frontend: localhost:5173
Backend:  localhost:8000
Database: SQLite (本地文件)
```

### 生产环境 (未来)
```
Frontend: Vercel / Netlify
Backend:  Railway / Fly.io
Database: PostgreSQL
AI: OpenRouter API
```

---

*最后更新: 2026-02-21*