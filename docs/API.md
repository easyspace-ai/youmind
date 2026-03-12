# YouMind API 文档

## 基础信息

- **Base URL**: `http://localhost:8000`
- **文档**: `http://localhost:8000/docs`
- **格式**: JSON

## 认证

当前无需认证（开发模式）

---

## 项目 API

### 获取项目列表

```http
GET /api/projects
```

**参数:**
- `status` (可选): 筛选状态 (active/archived)
- `skip` (可选): 跳过数量，默认 0
- `limit` (可选): 返回数量，默认 20

**响应:**
```json
[
  {
    "id": "uuid",
    "name": "项目名称",
    "description": "项目描述",
    "status": "active",
    "created_at": "2026-02-21T00:00:00",
    "updated_at": "2026-02-21T00:00:00"
  }
]
```

### 创建项目

```http
POST /api/projects
```

**请求体:**
```json
{
  "name": "项目名称",
  "description": "项目描述"
}
```

### 获取项目详情

```http
GET /api/projects/{id}
```

### 更新项目

```http
PATCH /api/projects/{id}
```

**请求体:**
```json
{
  "name": "新名称",
  "status": "archived"
}
```

### 删除项目

```http
DELETE /api/projects/{id}
```

### 获取项目消息

```http
GET /api/projects/{id}/messages
```

### 发送消息

```http
POST /api/projects/{id}/messages
```

**请求体:**
```json
{
  "content": "消息内容",
  "skill_id": "技能ID"
}
```

---

## 技能 API

### 获取技能列表

```http
GET /api/skills
```

**参数:**
- `category` (可选): 分类筛选
- `installed` (可选): 是否已安装
- `search` (可选): 搜索关键词

### 获取已安装技能

```http
GET /api/skills/installed
```

### 获取推荐技能

```http
GET /api/skills/recommended?limit=4
```

### 安装技能

```http
POST /api/skills/{id}/install
```

### 卸载技能

```http
POST /api/skills/{id}/uninstall
```

---

## 聊天 API

### 发送消息

```http
POST /api/chat
```

**请求体:**
```json
{
  "message": "你好",
  "project_id": "项目ID",
  "skill_id": "技能ID",
  "model": "可选，模型ID"
}
```

**响应:**
```json
{
  "id": "uuid",
  "project_id": "项目ID",
  "role": "assistant",
  "content": "AI回复内容",
  "created_at": "2026-02-21T00:00:00"
}
```

### 流式聊天

```http
POST /api/chat/stream
```

**响应:** Server-Sent Events (SSE)

---

## 错误响应

```json
{
  "detail": "错误信息"
}
```

**常见状态码:**
- `200`: 成功
- `201`: 创建成功
- `400`: 请求错误
- `404`: 资源不存在
- `500`: 服务器错误

---

*最后更新: 2026-02-21*