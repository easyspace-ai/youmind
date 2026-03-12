"""
文件上传模块测试：JSON资源创建 / 链接资源 / 列表 / 删除
注意：后端 POST /api/projects/{id}/resources 接受 JSON (ResourceCreate)，不是 multipart
"""
import asyncio, sys, httpx
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from tests.e2e.base import *

def get_auth_headers():
    r = httpx.post(f"{API_URL}/api/auth/login", json=TEST_USER, timeout=10)
    return {"Authorization": f"Bearer {r.json()['access_token']}"}

def get_or_create_project(headers):
    r = httpx.get(f"{API_URL}/api/projects", headers=headers, timeout=10)
    projects = r.json()
    if projects:
        return projects[0]["id"]
    r2 = httpx.post(f"{API_URL}/api/projects",
        json={"name": "E2E Upload Test", "description": ""},
        headers=headers, timeout=10)
    return r2.json()["id"]

async def run():
    async with async_playwright() as p:
        browser = await new_browser(p)
        _, page = await new_page(browser)

        headers = get_auth_headers()
        project_id = get_or_create_project(headers)

        # ── U01 API: 创建笔记资源（JSON） ─────────────────────────
        note_id = None
        try:
            r = httpx.post(f"{API_URL}/api/projects/{project_id}/resources",
                json={
                    "type": "note",
                    "name": "E2E测试笔记",
                    "content": "# E2E测试\n这是自动化测试创建的笔记内容。\nYouMind E2E Test Note.",
                },
                headers=headers, timeout=30)
            assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:200]}"
            note_id = r.json().get("id")
            record("U01 API创建笔记资源", True, f"id={str(note_id)[:8]}...")
        except Exception as e:
            record("U01 API创建笔记资源", False, str(e))

        # ── U02 API: 创建链接资源 ─────────────────────────────────
        link_id = None
        try:
            r = httpx.post(f"{API_URL}/api/projects/{project_id}/resources",
                json={
                    "type": "link",
                    "name": "测试链接",
                    "url": "https://example.com",
                    "content": "示例网站内容",
                },
                headers=headers, timeout=30)
            assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:200]}"
            link_id = r.json().get("id")
            record("U02 API创建链接资源", True, f"id={str(link_id)[:8]}...")
        except Exception as e:
            record("U02 API创建链接资源", False, str(e))

        # ── U03 API: 获取资源列表 ─────────────────────────────────
        try:
            r = httpx.get(f"{API_URL}/api/projects/{project_id}/resources",
                headers=headers, timeout=10)
            assert r.status_code == 200
            resources = r.json()
            assert isinstance(resources, list)
            record("U03 API获取资源列表", True, f"共{len(resources)}个文件")
        except Exception as e:
            record("U03 API获取资源列表", False, str(e))

        # ── U04 UI: 文件出现在项目页 ──────────────────────────────
        try:
            await login(page)
            await page.goto(f"{BASE_URL}/boards/{project_id}", timeout=10000)
            await page.wait_for_load_state("networkidle", timeout=8000)
            await page.wait_for_timeout(1000)
            path = await snap(page, "U04_resources_page")
            content = await page.content()
            found = "E2E测试笔记" in content or (note_id and str(note_id)[:8] in content)
            record("U04 UI资源出现在项目页", found, "找到资源" if found else "未在页面找到", path)
        except Exception as e:
            record("U04 UI资源出现在项目页", False, str(e))

        # ── U05 API: 删除笔记资源 ─────────────────────────────────
        try:
            assert note_id, "无笔记资源可删除"
            r = httpx.delete(f"{API_URL}/api/projects/{project_id}/resources/{note_id}",
                headers=headers, timeout=10)
            assert r.status_code in [200, 204], f"HTTP {r.status_code}: {r.text[:100]}"
            record("U05 API删除笔记资源", True)
        except Exception as e:
            record("U05 API删除笔记资源", False, str(e))

        # ── U06 API: 删除链接资源 ─────────────────────────────────
        try:
            assert link_id, "无链接资源可删除"
            r = httpx.delete(f"{API_URL}/api/projects/{project_id}/resources/{link_id}",
                headers=headers, timeout=10)
            assert r.status_code in [200, 204], f"HTTP {r.status_code}: {r.text[:100]}"
            record("U06 API删除链接资源", True)
        except Exception as e:
            record("U06 API删除链接资源", False, str(e))

        await browser.close()
        print_report("文件上传模块")
        save_report("文件上传模块")

if __name__ == "__main__":
    asyncio.run(run())
