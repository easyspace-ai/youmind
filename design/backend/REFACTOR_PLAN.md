# YouMind Clone 后端重构计划

## 🎯 重构目标

基于现有 YouMind Clone 项目，重构后端以支持新的 UI 设计和功能需求。

## 📋 核心功能模块

### 1. 项目管理 (Project)
- 创建/编辑/删除项目
- 项目列表查询
- 项目详情
- 项目归档/恢复

### 2. 技能管理 (Skill)
- 技能 CRUD
- 技能分类（公开/私有）
- 技能使用统计
- 技能模板

### 3. 会话管理 (Session)
- 每个项目支持多个会话
- 会话 CRUD
- 会话消息历史
- 会话状态管理

### 4. 知识库 (Knowledge)
- 文档上传（PDF/Word/TXT/Markdown）
- 文档解析和索引
- 向量检索
- 知识关联

### 5. AI 集成
- 多模型支持（OpenRouter/本地）
- 提示词管理
- 流式响应
- 思考过程展示

## 🏗️ 技术架构

### 技术栈
- **语言**: Go 1.21+
- **Web 框架**: Gin
- **数据库**: PostgreSQL + SQLite (开发)
- **ORM**: GORM
- **缓存**: Redis (可选)
- **向量库**: Milvus/Chroma (知识库)
- **消息队列**: NATS (可选)

### 目录结构
```
youmind-backend/
├── cmd/
│   └── server/
│       └── main.go          # 入口文件
├── internal/
│   ├── handler/             # HTTP 处理器
│   │   ├── project_handler.go
│   │   ├── skill_handler.go
│   │   ├── session_handler.go
│   │   ├── knowledge_handler.go
│   │   └── ai_handler.go
│   ├── service/             # 业务逻辑
│   │   ├── project_service.go
│   │   ├── skill_service.go
│   │   ├── session_service.go
│   │   ├── knowledge_service.go
│   │   └── ai_service.go
│   ├── model/               # 数据模型
│   │   ├── project.go
│   │   ├── skill.go
│   │   ├── session.go
│   │   ├── message.go
│   │   └── knowledge.go
│   ├── repository/          # 数据访问
│   │   ├── project_repo.go
│   │   ├── skill_repo.go
│   │   └── ...
│   ├── middleware/          # 中间件
│   │   ├── auth.go
│   │   ├── cors.go
│   │   └── logger.go
│   └── config/              # 配置
│       └── config.go
├── pkg/                     # 公共包
│   ├── utils/
│   └── response/
├── uploads/                 # 上传文件
├── scripts/                 # 脚本
├── go.mod
├── go.sum
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 📡 API 接口设计

### 项目接口
```
POST   /api/v1/projects          # 创建项目
GET    /api/v1/projects          # 获取项目列表
GET    /api/v1/projects/:id      # 获取项目详情
PUT    /api/v1/projects/:id      # 更新项目
DELETE /api/v1/projects/:id      # 删除项目
POST   /api/v1/projects/:id/archive   # 归档项目
```

### 技能接口
```
POST   /api/v1/skills            # 创建技能
GET    /api/v1/skills            # 获取技能列表
GET    /api/v1/skills/:id        # 获取技能详情
PUT    /api/v1/skills/:id        # 更新技能
DELETE /api/v1/skills/:id        # 删除技能
POST   /api/v1/skills/:id/use    # 使用技能
```

### 会话接口
```
POST   /api/v1/projects/:projectId/sessions     # 创建会话
GET    /api/v1/projects/:projectId/sessions     # 获取会话列表
GET    /api/v1/sessions/:id                     # 获取会话详情
DELETE /api/v1/sessions/:id                     # 删除会话
GET    /api/v1/sessions/:id/messages            # 获取消息历史
POST   /api/v1/sessions/:id/messages            # 发送消息
```

### 知识库接口
```
POST   /api/v1/projects/:projectId/knowledge    # 上传文档
GET    /api/v1/projects/:projectId/knowledge    # 获取文档列表
GET    /api/v1/knowledge/:id                    # 获取文档详情
DELETE /api/v1/knowledge/:id                    # 删除文档
POST   /api/v1/knowledge/:id/index              # 建立索引
```

### AI 接口
```
POST   /api/v1/ai/chat           # AI 对话
POST   /api/v1/ai/research       # 深度研究
POST   /api/v1/ai/summarize      # 文档总结
```

## 📊 数据库设计

### projects 表
```sql
CREATE TABLE projects (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    user_id UUID,
    is_archived BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### skills 表
```sql
CREATE TABLE skills (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    definition JSONB,
    is_public BOOLEAN DEFAULT FALSE,
    usage_count INTEGER DEFAULT 0,
    user_id UUID,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### sessions 表
```sql
CREATE TABLE sessions (
    id UUID PRIMARY KEY,
    project_id UUID REFERENCES projects(id),
    title VARCHAR(255),
    skill_id UUID REFERENCES skills(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### messages 表
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY,
    session_id UUID REFERENCES sessions(id),
    role VARCHAR(20) NOT NULL, -- 'user' | 'assistant'
    content TEXT NOT NULL,
    thinking TEXT,
    thinking_time INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### knowledge_documents 表
```sql
CREATE TABLE knowledge_documents (
    id UUID PRIMARY KEY,
    project_id UUID REFERENCES projects(id),
    title VARCHAR(255) NOT NULL,
    file_path VARCHAR(500),
    content_type VARCHAR(50),
    file_size INTEGER,
    indexed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🚀 开发计划

### Phase 1: 基础框架 (2 天)
- [ ] 项目初始化
- [ ] 数据库模型
- [ ] 基础 API 框架
- [ ] 配置管理

### Phase 2: 核心功能 (3 天)
- [ ] 项目管理 API
- [ ] 技能管理 API
- [ ] 会话管理 API
- [ ] 消息管理 API

### Phase 3: 高级功能 (3 天)
- [ ] 知识库上传
- [ ] 文档解析
- [ ] AI 集成
- [ ] 流式响应

### Phase 4: 测试部署 (2 天)
- [ ] 单元测试
- [ ] 集成测试
- [ ] Docker 部署
- [ ] 性能优化

## 📝 注意事项

1. 保持 API 向后兼容
2. 完善的错误处理
3. 日志记录
4. 性能监控
5. 安全认证

---

**开始时间**: 2026-02-19  
**预计完成**: 2026-02-26  
**状态**: 准备中
