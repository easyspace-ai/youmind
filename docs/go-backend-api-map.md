# YouMind Python → Go 后端 API 一览

本文档梳理了当前 Python FastAPI 后端的主要接口与数据模型，为 Go Gin + Postgres 重写提供参考。

## 基础

- **Base URL（现状）**: `http://localhost:8000`
- **统一前缀**: `/api`
- **认证**:
  - 当前文档中标注为「无需认证（开发模式）」；实际代码中多数业务接口依赖 `get_current_user`，即需要 Bearer Token。

## Auth 模块（/api/auth）

- `POST /api/auth/register`
  - 请求体: `UserCreate { username, email, password }`
  - 逻辑: 校验用户名/邮箱唯一，写入 `users` 表，初始化积分字段，并通过 `ai_base_client.ensure_workspace(user.id)` 创建工作区。
  - 响应: `UserResponse { id, username, email, subscription_plan, credits_balance, credits_used, created_at }`

- `POST /api/auth/login`
  - 请求体: 兼容 JSON 和 `application/x-www-form-urlencoded`，字段 `username`, `password`。
  - 逻辑: 验证用户名密码（bcrypt），使用 JWT(`sub=user.id`) 生成 `access_token`。
  - 响应: `Token { access_token, token_type: "bearer" }`

- `GET /api/auth/me`
  - 鉴权: Bearer Token → `get_current_user`
  - 响应: `UserResponse`（包含订阅与积分字段）。

- `PATCH /api/auth/me`
  - 请求体: `UserUpdate { username?, email? }`
  - 逻辑: 更新当前用户基础信息。

## Projects 模块（/api/projects）

### Project

- `GET /api/projects`
  - Query: `status?`, `skip?`, `limit?`
  - 鉴权: 当前用户
  - 逻辑: 按 `user_id` 过滤，按 `updated_at` 降序分页。
  - 响应: `List[ProjectResponse]`

- `GET /api/projects/{project_id}`
  - 鉴权: 当前用户且 `projects.user_id == current_user.id`
  - 找不到返回 404。

- `POST /api/projects`
  - 请求体: `ProjectCreate { name, description?, cover_image? }`
  - 逻辑: 创建项目，绑定到 `current_user.id`。

- `PATCH /api/projects/{project_id}`
  - 请求体: `ProjectUpdate { name?, description?, cover_image?, status? }`
  - 逻辑: 局部更新，保持审计字段。

- `DELETE /api/projects/{project_id}`
  - 逻辑: 删除项目，级联删除 `messages` 与 `resources`。

### Messages

- `GET /api/projects/{project_id}/messages`
  - Query: `skip?`, `limit?`（默认 50）
  - 逻辑: 按 `created_at` 升序返回该项目下消息。

- `POST /api/projects/{project_id}/messages`
  - 请求体: `MessageCreate { content, skill_id?, attachments? }`
  - 逻辑: 校验项目归属后，写入一条 `role="user"` 消息。

- `PATCH /api/projects/{project_id}/messages/{message_id}`
  - 请求体: `MessageUpdate { content }`
  - 逻辑: 更新消息内容。

- `DELETE /api/projects/{project_id}/messages/{message_id}`
  - 逻辑: 删除指定消息。

### Resources & Upload

- `GET /api/projects/{project_id}/resources`
  - Query: `resource_type?`
  - 返回项目下 `resources` 列表，可按类型过滤。

- `POST /api/projects/{project_id}/resources`
  - 请求体: `ResourceCreate { type, name, content?, url?, size? }`
  - 逻辑:
    - 若 `type=="link"` 且有 `url`：使用 `httpx` 抓取页面、`readability` + `markdownify` 清洗内容，写入 `content` 与 `name`。
    - 若为 `note` 或 `link` 且有内容：通过 `ai_base_client.upload_document` 上传到 AI Base，并在本地存预览。

- `PATCH /api/projects/{project_id}/resources/{resource_id}`
  - 请求体: `ResourceUpdate { name?, content?, url? }`

- `DELETE /api/projects/{project_id}/resources/{resource_id}`
  - 删除资源记录。

- `POST /api/projects/{project_id}/upload`
  - Form: `file: UploadFile`
  - 逻辑:
    - 校验扩展名与 MIME 类型（PDF/DOC/DOCX/TXT/MD/JPG/PNG）。
    - 校验项目归属。
    - 通过 `ai_base_client.upload_document` 上传文件。
    - 在 `resources` 表中创建一条 `type="document"` 资源记录。

## Chat 模块（/api/chat）

- `POST /api/chat`
  - 请求体: `ChatRequest { message, project_id?, skill_id?, attachments?, model?, mode?="chat" }`
  - 主要流程：
    - 检查用户积分 `credits_balance` > 0。
    - 若 `project_id` 缺失，则为用户创建一个“新对话”项目。
    - 保存用户消息到 `messages` 表（`role="user"`）。
    - 若有 `skill_id`，从 `skills` 表读取技能，将其 `description` 作为系统提示拼到消息前。
    - 使用 `ai_base_client.chat(user_id, final_message, mode)` 调用 AI。
    - 使用 `StreamParser` 解析响应，提取文本结果。
    - 保存 AI 回复到 `messages`（`role="assistant"`）。
    - 使用 `TokenBillingService` 按 `prompt_tokens` / `completion_tokens` / `model_id` 计费，写入 `transactions` 并更新用户积分。
  - 响应: `MessageResponse`（AI 消息）。

- `POST /api/chat/stream`
  - 请求体: 同 `ChatRequest`。
  - 响应: SSE (`text/event-stream`)，事件结构如 `StreamEvent { type, value }`：
    - 持续从 `ai_base_client.stream_chat` 读取 chunk，使用 `StreamParser` 解析。
    - 每个内容块通过 SSE `data: { ... }\n\n` 推送到前端。
    - 累积完整回复后写入 `messages`，并调用 `TokenBillingService` 进行计费。
  - 错误情况会通过 SSE 推送 `type="error"` 事件。

## Skills 模块（/api/skills）

- `GET /api/skills`
  - Query: `category?`, `installed?`, `search?`
  - 返回技能列表 `SkillResponse`。

- `GET /api/skills/installed`
  - 返回当前用户已安装技能。

- `GET /api/skills/recommended?limit=4`
  - 返回推荐技能。

- `POST /api/skills/{id}/install`
  - 标记技能为已安装或为用户创建个人技能实例。

- `POST /api/skills/{id}/uninstall`
  - 取消安装。

## Models 模块（/api/models）

- `GET /api/models`
  - 代理 OpenRouter 模型列表，内部带 1 小时缓存。\n  - 只保留前端需要的字段：`id`, `name`, `context_length`, `pricing.prompt`, `pricing.completion`。\n  - 响应: `{ models: [...], default_model }`，`default_model` 来自配置。

## User / Billing 模块（概览）

- 基于 `User`, `Transaction` 模型和相关 schema（`UserBalanceResponse`, `TransactionResponse`, `UsageResponse`）：
  - 用户积分余额查询。
  - 积分交易流水查询。
  - 用量统计。

## 核心数据模型摘要（SQLite → Postgres 对应）

- `users`
  - `id (String(36), PK)`, `username`, `email`, `hashed_password`\n  - 订阅字段：`subscription_plan`, `credits_balance`, `credits_used`\n  - 时间：`created_at`

- `projects`
  - `id (String(36), PK)`, `user_id (FK -> users.id)`, `name`, `description`, `cover_image`, `status`\n  - `created_at`, `updated_at`

- `messages`
  - `id (String(36), PK)`, `project_id (FK -> projects.id)`, `role`, `content`, `skill_id`, `attachments(JSON)`\n  - `created_at`

- `resources`
  - `id (String(36), PK)`, `project_id (FK -> projects.id)`, `type`, `name`, `content`, `url`, `size`, `created_at`

- `skills`
  - `id (String(36), PK)`, `name`, `description`, `icon`, `category`, `author`, `users_count`, `rating`, `tags(JSON)`\n  - `system_prompt`, `is_installed`, `is_personal`, `is_recommended`, `created_at`, `updated_at`

- `transactions`
  - `id (String(36), PK)`, `user_id (FK -> users.id)`, `amount`, `reason`\n  - Token 维度：`prompt_tokens`, `completion_tokens`, `model_id`\n  - 关联：`project_id`, `message_id`\n  - `created_at`

