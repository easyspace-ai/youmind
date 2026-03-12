# YouMind E2E 浏览器测试

## 方案

- **框架**: Playwright (Python)
- **浏览器**: Chromium Headless Shell（已缓存，路径见 SHARED_INFO.md）
- **截图**: 每个关键步骤自动截图 → `/tmp/ym_test/`
- **报告**: 每次运行输出 Markdown 报告 → `/tmp/ym_test/report.md`

## 测试模块

| 模块 | 文件 | 用例数 |
|------|------|--------|
| 认证（注册/登录/登出） | `test_auth.py` | 6 |
| 项目增删改查 | `test_projects.py` | 8 |
| AI 对话 | `test_chat.py` | 5 |
| Skill 增删改查 | `test_skills.py` | 6 |
| 文件上传 | `test_upload.py` | 4 |
| 完整冒烟流程 | `test_smoke.py` | 全流程串联 |

## 运行

```bash
# 全量
python3 tests/e2e/run_all.py

# 单模块
python3 tests/e2e/test_auth.py
python3 tests/e2e/test_projects.py
python3 tests/e2e/test_chat.py
python3 tests/e2e/test_skills.py
python3 tests/e2e/test_upload.py

# 冒烟测试（快速验证）
python3 tests/e2e/test_smoke.py
```

## 测试账号

- 用户名: `testuser`
- 密码: `test123456`
- 注册用邮箱前缀: `e2e_test_`

## 截图位置

`/tmp/ym_test/YYYY-MM-DD_HH-MM-SS/` 下按模块分目录
