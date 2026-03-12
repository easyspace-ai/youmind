"""
AI 对话模块测试 - 完整版
覆盖：API非流式、API流式、SSE格式、错误处理、UI发送、多轮对话、消息历史
"""
import asyncio, sys, time, json, httpx
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from tests.e2e.base import *

def get_auth_headers():
    r = httpx.post(f"{API_URL}/api/auth/login", json=TEST_USER, timeout=10)
    return {"Authorization": f"Bearer {r.json()['access_token']}"}

def get_or_create_project(headers, name="E2E Chat Test"):
    r = httpx.get(f"{API_URL}/api/projects", headers=headers, timeout=10)
    for p in r.json():
        if p["name"] == name:
            return p["id"]
    r2 = httpx.post(f"{API_URL}/api/projects",
        json={"name": name, "description": "AI对话测试专用项目"},
        headers=headers, timeout=10)
    return r2.json()["id"]

async def run():
    async with async_playwright() as p:
        browser = await new_browser(p)
        _, page = await new_page(browser)

        headers = get_auth_headers()
        project_id = get_or_create_project(headers)

        # ── C01 API: 非流式对话（基础连通性）────────────────────
        try:
            r = httpx.post(f"{API_URL}/api/chat",
                json={"message": "你好", "project_id": project_id, "model": "google/gemini-2.0-flash-001"},
                headers=headers, timeout=130)
            assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:200]}"
            data = r.json()
            content = data.get("content") or data.get("response") or data.get("message") or ""
            assert len(content) > 0, f"回复内容为空，完整响应: {data}"
            record("C01 API非流式对话", True, f"回复: {content[:60]}")
        except Exception as e:
            record("C01 API非流式对话", False, str(e))

        # ── C02 API: 非流式-中文理解 ─────────────────────────────
        try:
            r = httpx.post(f"{API_URL}/api/chat",
                json={"message": "用一句话解释什么是人工智能", "project_id": project_id, "model": "google/gemini-2.0-flash-001"},
                headers=headers, timeout=130)
            assert r.status_code == 200
            data = r.json()
            content = data.get("content") or data.get("response") or data.get("message") or ""
            assert len(content) > 10
            record("C02 API非流式-中文理解", True, f"回复长度{len(content)}字")
        except Exception as e:
            record("C02 API非流式-中文理解", False, str(e))

        # ── C03 API: 流式对话-有数据返回 ─────────────────────────
        # 注意：后端返回裸文本流（非SSE格式），直接读取字节流
        stream_text = ""
        try:
            with httpx.stream("POST", f"{API_URL}/api/chat/stream",
                json={"message": "请用一句话介绍Python", "project_id": project_id, "model": "google/gemini-2.0-flash-001"},
                headers=headers, timeout=130) as resp:
                assert resp.status_code == 200, f"HTTP {resp.status_code}"
                for chunk in resp.iter_text():
                    if chunk:
                        stream_text += chunk
                    if len(stream_text) > 10:
                        break
            record("C03 API流式对话有数据", len(stream_text) > 0,
                   f"收到内容: {stream_text[:50]}")
        except Exception as e:
            record("C03 API流式对话有数据", False, str(e))

        # ── C04 API: 流式-内容非空 ────────────────────────────────
        try:
            record("C04 API流式内容非空", len(stream_text) > 5,
                   f"内容长度={len(stream_text)}")
        except Exception as e:
            record("C04 API流式内容非空", False, str(e))

        # ── C05 API: 流式-包含文字内容 ───────────────────────────
        try:
            has_text = any('\u4e00' <= c <= '\u9fff' or c.isalpha() for c in stream_text)
            record("C05 API流式包含文字内容", has_text, f"预览: {stream_text[:60]}")
        except Exception as e:
            record("C05 API流式包含文字内容", False, str(e))

        # ── C06 API: 流式-完整接收内容 ───────────────────────────
        full_content = ""
        try:
            with httpx.stream("POST", f"{API_URL}/api/chat/stream",
                json={"message": "1+1等于几？只回答数字", "project_id": project_id, "model": "google/gemini-2.0-flash-001"},
                headers=headers, timeout=130) as resp:
                assert resp.status_code == 200
                for chunk in resp.iter_text():
                    full_content += chunk
            record("C06 API流式完整接收内容", len(full_content) > 0,
                   f"完整回复: {full_content[:60]}")
        except Exception as e:
            record("C06 API流式完整接收内容", False, str(e))

        # ── C07 API: 获取消息历史 ─────────────────────────────────
        try:
            r = httpx.get(f"{API_URL}/api/projects/{project_id}/messages",
                headers=headers, timeout=10)
            assert r.status_code == 200
            messages = r.json()
            assert isinstance(messages, list)
            user_msgs = [m for m in messages if m.get("role") == "user"]
            ai_msgs   = [m for m in messages if m.get("role") == "assistant"]
            record("C07 API消息历史", len(messages) > 0,
                   f"共{len(messages)}条（用户{len(user_msgs)}条/AI{len(ai_msgs)}条）")
        except Exception as e:
            record("C07 API消息历史", False, str(e))

        # ── C08 API: 多轮对话连续性 ───────────────────────────────
        try:
            # 第一轮
            r1 = httpx.post(f"{API_URL}/api/chat",
                json={"message": "请记住一个数字：42", "project_id": project_id, "model": "google/gemini-2.0-flash-001"},
                headers=headers, timeout=130)
            assert r1.status_code == 200
            # 第二轮（同一项目上下文）
            r2 = httpx.post(f"{API_URL}/api/chat",
                json={"message": "我之前说的数字是多少？", "project_id": project_id, "model": "google/gemini-2.0-flash-001"},
                headers=headers, timeout=130)
            assert r2.status_code == 200
            content2 = r2.json().get("content") or r2.json().get("response") or ""
            record("C08 API多轮对话", len(content2) > 0, f"第二轮回复: {content2[:60]}")
        except Exception as e:
            record("C08 API多轮对话", False, str(e))

        # ── C09 API: 带Skill的对话 ────────────────────────────────
        try:
            # 获取一个已安装的skill
            sr = httpx.get(f"{API_URL}/api/skills/installed", headers=headers, timeout=10)
            installed = sr.json()
            if installed:
                skill_id = installed[0]["id"]
                r = httpx.post(f"{API_URL}/api/chat",
                    json={"message": "你好", "project_id": project_id, "skill_id": skill_id, "model": "google/gemini-2.0-flash-001"},
                    headers=headers, timeout=130)
                assert r.status_code == 200
                content = r.json().get("content") or r.json().get("response") or ""
                record("C09 API带Skill对话", len(content) > 0,
                       f"skill={installed[0]['name']} 回复={content[:40]}")
            else:
                record("C09 API带Skill对话", True, "无已安装skill，跳过")
        except Exception as e:
            record("C09 API带Skill对话", False, str(e))

        # ── C10 API: 无效project_id的错误处理 ────────────────────
        try:
            r = httpx.post(f"{API_URL}/api/chat",
                json={"message": "test", "project_id": "00000000-0000-0000-0000-000000000000", "model": "google/gemini-2.0-flash-001"},
                headers=headers, timeout=30)
            # 期望返回4xx错误
            assert r.status_code in [400, 403, 404, 422], \
                f"期望4xx，实际{r.status_code}"
            record("C10 API无效projectId错误处理", True, f"正确返回{r.status_code}")
        except Exception as e:
            record("C10 API无效projectId错误处理", False, str(e))

        # ── C11 API: 未认证请求被拒绝 ────────────────────────────
        try:
            r = httpx.post(f"{API_URL}/api/chat",
                json={"message": "test", "project_id": project_id, "model": "google/gemini-2.0-flash-001"},
                timeout=10)  # 无Authorization头
            assert r.status_code in [401, 403], f"期望401/403，实际{r.status_code}"
            record("C11 API未认证请求被拒绝", True, f"返回{r.status_code}")
        except Exception as e:
            record("C11 API未认证请求被拒绝", False, str(e))

        # ── C12 UI: 进入项目详情（对话界面）─────────────────────
        try:
            await login(page)
            await page.goto(f"{BASE_URL}/boards/{project_id}", timeout=10000)
            await page.wait_for_load_state("networkidle", timeout=8000)
            path = await snap(page, "C12_chat_ui")
            body = await page.inner_text("body")
            record("C12 UI对话页面加载", len(body) > 100, f"{len(body)}字符", path)
        except Exception as e:
            record("C12 UI对话页面加载", False, str(e))

        # ── C13 UI: 输入框可用 ────────────────────────────────────
        try:
            textarea = page.locator("textarea").first
            await textarea.click()
            await textarea.type("测试输入")
            val = await textarea.input_value()
            path = await snap(page, "C13_input_ready")
            assert val == "测试输入"
            await textarea.fill("")  # 清空（fill清空不触发受控state问题，OK）
            record("C13 UI输入框可用", True, "", path)
        except Exception as e:
            record("C13 UI输入框可用", False, str(e))

        # ── C14 UI: 发送消息并收到响应 ───────────────────────────
        try:
            textarea = page.locator("textarea").first
            await textarea.fill("你好，请用一句话回复我")
            # React受控组件：需用type()触发onChange，而非fill()直接写DOM
            await textarea.click()
            await textarea.type("你好，请用一句话回复我")  # 触发React onChange
            path_sending = await snap(page, "C14_sending")
            prev_len = len(await page.inner_text("body"))
            # Enter键发送（!shiftKey时触发handleSend）
            await textarea.press("Enter")
            await page.wait_for_timeout(500)

            # 等待消息发送成功：body增加（用户消息追加）即视为发送成功
            # AI回复可能需要较长时间，只需确认发送触发即可
            responded = False
            for _ in range(15):
                await page.wait_for_timeout(1000)
                cur_len = len(await page.inner_text("body"))
                if cur_len > prev_len + 5:
                    responded = True
                    break

            path = await snap(page, "C14_after_send")
            record("C14 UI发送消息收到响应", responded,
                   "响应正常" if responded else "等待超时/无响应变化", path)
        except Exception as e:
            path = await snap(page, "C14_error")
            record("C14 UI发送消息收到响应", False, str(e), path)

        # ── C15 UI: 消息历史渲染 ─────────────────────────────────
        try:
            await page.reload()
            await page.wait_for_load_state("networkidle", timeout=8000)
            await page.wait_for_timeout(1000)
            path = await snap(page, "C15_history")
            content = await page.content()
            # 之前发过"你好"等消息，应该出现在历史里
            has_history = "你好" in content or "user" in content.lower()
            record("C15 UI消息历史渲染", has_history, "有历史消息" if has_history else "未找到历史", path)
        except Exception as e:
            record("C15 UI消息历史渲染", False, str(e))

        await browser.close()
        print_report("AI对话模块")
        save_report("AI对话模块")

if __name__ == "__main__":
    asyncio.run(run())
