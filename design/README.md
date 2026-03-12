# YouMind Clone - AI 角色管理系统

## 🎯 项目概述

基于 YouMind.com 设计灵感创建的 AI 角色管理系统，完全符合用户指定的 UI 原则和功能需求。

## ✨ 核心特性

### UI 设计（已实现）
- ✅ **左侧顶部**：新建项目按钮
- ✅ **左侧中部**：项目 Tab（默认激活）
- ✅ **左侧下部**：技能 Tab
- ✅ **项目列表**：显示近期项目
- ✅ **项目卡片**：网格布局展示
- ✅ **活动流**：实时动态更新

### 功能规划
1. **项目管理** - 创建、编辑、删除项目
2. **多 Session 对话** - 每个项目支持多个对话会话
3. **知识库** - 支持 PDF/Word/TXT/Markdown 文档上传
4. **技能管理** - 技能的增删改查
5. **角色定制** - 自定义 AI 角色提示词和行为

## 🚀 快速开始

### 安装依赖
```bash
npm install
```

### 启动开发服务器
```bash
npm run dev
```

### 访问地址
http://localhost:3000

## 📁 项目结构

```
youmind-clone-design/
├── src/
│   ├── components/
│   │   ├── Sidebar.tsx          # 左侧导航栏
│   │   ├── ProjectGrid.tsx      # 项目网格
│   │   └── ActivityFeed.tsx     # 活动流
│   ├── styles/
│   │   ├── Sidebar.css
│   │   ├── ProjectGrid.css
│   │   └── ActivityFeed.css
│   ├── App.tsx                  # 主应用组件
│   ├── App.css                  # 主样式
│   └── main.tsx                 # 入口文件
├── package.json
├── vite.config.ts
├── tsconfig.json
└── index.html
```

## 🎨 设计特点

### 配色方案
- **主色**：紫色渐变 (#667eea → #764ba2)
- **背景**：白色/浅灰
- **文字**：深灰/中灰
- **强调**：紫色

### 响应式设计
- 左侧边栏固定宽度 (280px)
- 主内容区自适应
- 卡片网格自动布局
- 悬停效果和过渡动画

## 🛠️ 技术栈

- **前端框架**：React 18
- **开发语言**：TypeScript 5
- **构建工具**：Vite 5
- **图标库**：Lucide React
- **样式**：原生 CSS

## 📋 开发计划

### Phase 1: UI 完成 ✅
- [x] 左侧导航栏
- [x] 项目网格
- [x] 活动流
- [x] 响应式设计

### Phase 2: 后端开发 🔄
- [ ] API 设计
- [ ] 数据库模型
- [ ] 用户认证
- [ ] 项目 CRUD

### Phase 3: 核心功能 📋
- [ ] 多 Session 对话
- [ ] 知识库管理
- [ ] 技能系统
- [ ] AI 集成

### Phase 4: 高级功能 📋
- [ ] 文档上传和解析
- [ ] 向量检索
- [ ] 深度研究模式
- [ ] 定时任务

## 🌐 部署

### 生产构建
```bash
npm run build
```

### 预览构建
```bash
npm run preview
```

## 📝 注意事项

1. 当前为前端演示版本
2. 数据使用 mock，未连接真实后端
3. 后续将实现完整后端 API

## 🎯 下一步

1. 实现后端 API（Go/FastAPI）
2. 集成数据库（PostgreSQL + Milvus）
3. 添加用户认证系统
4. 实现 AI 角色对话功能
5. 添加知识库上传和检索

---

**开发时间**：2026-02-19  
**版本**：v1.0.0  
**状态**：前端演示版 ✅
