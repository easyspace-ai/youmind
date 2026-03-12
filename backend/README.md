# YouMind Backend

Python FastAPI 后端服务

## 技术栈

- **FastAPI** - 现代 Python Web 框架
- **SQLAlchemy** - 异步 ORM
- **SQLite** - 轻量级数据库
- **OpenRouter** - AI API (Gemini 3.1 Pro)

## 快速开始

### 1. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并填入配置：

```bash
cp .env.example .env
```

编辑 `.env`：
```
OPENROUTER_API_KEY=your_api_key_here
```

### 4. 初始化数据库

```bash
python init_db.py
```

### 5. 启动服务

```bash
uvicorn main:app --reload --port 8000
```

访问：
- API: http://localhost:8000
- 文档: http://localhost:8000/docs

## API 端点

### 项目管理

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/projects | 获取项目列表 |
| GET | /api/projects/{id} | 获取项目详情 |
| POST | /api/projects | 创建项目 |
| PATCH | /api/projects/{id} | 更新项目 |
| DELETE | /api/projects/{id} | 删除项目 |
| GET | /api/projects/{id}/messages | 获取消息列表 |
| POST | /api/projects/{id}/messages | 发送消息 |
| GET | /api/projects/{id}/resources | 获取资源列表 |
| POST | /api/projects/{id}/resources | 添加资源 |

### 技能管理

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/skills | 获取技能列表 |
| GET | /api/skills/installed | 获取已安装技能 |
| GET | /api/skills/recommended | 获取推荐技能 |
| GET | /api/skills/{id} | 获取技能详情 |
| POST | /api/skills | 创建技能 |
| POST | /api/skills/{id}/install | 安装技能 |
| POST | /api/skills/{id}/uninstall | 卸载技能 |

### AI 聊天

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/chat | 发送消息获取回复 |
| POST | /api/chat/stream | 流式获取回复 |

## 项目结构

```
youbmind-backend/
├── app/
│   ├── api/              # API 路由
│   │   ├── projects.py   # 项目 API
│   │   ├── skills.py     # 技能 API
│   │   └── chat.py       # 聊天 API
│   ├── core/             # 核心配置
│   │   ├── config.py     # 应用配置
│   │   └── database.py   # 数据库配置
│   ├── models/           # 数据模型
│   │   ├── models.py     # ORM 模型
│   │   └── schemas.py    # Pydantic 模型
│   └── services/         # 服务层
│       └── ai_service.py # AI 服务
├── data/                 # 数据库文件
├── main.py              # 应用入口
├── init_db.py           # 数据库初始化
├── requirements.txt     # 依赖列表
└── .env                 # 环境变量
```