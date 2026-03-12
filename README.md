# YouMind - AI 创作工作室

> 一个现代化的 AI 辅助创作平台，帮助用户管理项目、技能和 AI 对话。

## 📁 项目结构

```
youmind-project/
├── README.md                 # 项目概览（本文件）
├── PROGRESS.md               # 开发进度
├── ARCHITECTURE.md           # 技术架构
├── start.sh                  # 启动脚本
├── stop.sh                   # 停止脚本
│
├── frontend/                 # 前端项目 (React + TypeScript)
│   ├── src/
│   │   ├── components/       # 通用组件
│   │   │   ├── AIChatBox.tsx # AI 对话框
│   │   │   ├── GlobalSearch.tsx # 搜索组件
│   │   │   └── ui/           # UI 组件库
│   │   ├── pages/           # 页面组件
│   │   │   ├── HomePage.tsx  # 主页
│   │   │   ├── ProjectList.tsx # 项目列表
│   │   │   ├── ProjectDetail.tsx # 项目详情
│   │   │   ├── SkillList.tsx # 技能市场
│   │   │   └── Settings.tsx  # 设置
│   │   ├── stores/          # 状态管理
│   │   ├── services/        # API 服务
│   │   └── config/          # 配置文件
│   ├── public/              # 静态资源
│   ├── package.json
│   └── .env                 # 环境变量
│
├── backend/                  # 后端项目 (Python FastAPI)
│   ├── app/
│   │   ├── api/             # API 路由
│   │   │   ├── projects.py  # 项目 API
│   │   │   ├── skills.py    # 技能 API
│   │   │   └── chat.py      # 聊天 API
│   │   ├── models/          # 数据模型
│   │   ├── services/        # 业务逻辑
│   │   │   └── ai_service.py # AI 服务
│   │   └── core/            # 核心配置
│   ├── data/                # SQLite 数据库
│   ├── main.py              # 入口文件
│   ├── init_db.py           # 数据库初始化
│   ├── requirements.txt
│   └── .env                 # 环境变量
│
├── docs/                    # 文档
│   ├── API.md               # API 文档
│   └── youmind-analysis.md  # 项目分析
│
└── assets/                  # 资源文件
    ├── screenshots/         # 截图
    └── designs/             # 设计稿
```

## 🚀 快速开始

### 环境要求

- Node.js 18+
- Python 3.10+
- SQLite 3

### 一键启动

```bash
cd youmind-project
./start.sh
```

### 手动启动

#### 启动后端

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install greenlet  # 依赖
python init_db.py              # 初始化数据库
uvicorn main:app --reload --port 8000
```

#### 启动前端

```bash
cd frontend
npm install
npm run dev
```

### 访问

- **前端**: http://localhost:5173
- **后端**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs

## 🛠️ 技术栈

### 前端
| 技术 | 版本 | 用途 |
|------|------|------|
| React | 18 | UI 框架 |
| TypeScript | 5.0+ | 类型安全 |
| Vite | 5.4 | 构建工具 |
| Tailwind CSS | 3.4 | 样式框架 |
| Zustand | 4.5 | 状态管理 |
| React Router | 6 | 路由管理 |

### 后端
| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.10+ | 编程语言 |
| FastAPI | 0.109 | Web 框架 |
| SQLAlchemy | 2.0 | ORM |
| SQLite | 3 | 数据库 |
| OpenRouter | - | AI API (Gemini 3.1 Pro) |

## 📋 功能模块

| 模块 | 状态 | 描述 |
|------|------|------|
| 主页 | ✅ | AI 对话框、快捷技能 |
| 项目管理 | ✅ | CRUD、归档、搜索 |
| 技能市场 | ✅ | 浏览、安装、卸载 |
| AI 聊天 | ✅ | 流式响应、技能调用 |
| 设置 | ✅ | 用户偏好 |
| 用户系统 | ⏳ | 登录注册 |

## 🔧 配置

### 后端环境变量 (backend/.env)

```env
# OpenRouter API Key (必填)
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
DEFAULT_MODEL=openrouter/google/gemini-3-pro-preview
```

### 前端环境变量 (frontend/.env)

```env
VITE_API_URL=http://localhost:8000
```

## 📸 截图

截图保存在 `assets/screenshots/` 目录。

## 🔗 相关链接

- **GitHub**: https://github.com/mjscjj/youmind-project
- **API 文档**: http://localhost:8000/docs

## 📝 开发规范

### Git 提交规范

```
feat: 新功能
fix: 修复 bug
docs: 文档更新
refactor: 重构
style: 代码格式
test: 测试
chore: 构建/工具
```

### 分支管理

- `main` - 主分支
- `feature/*` - 功能分支
- `fix/*` - 修复分支

---

*最后更新: 2026-02-21*