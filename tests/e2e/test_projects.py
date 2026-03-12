"""
项目模块测试：创建 / 列表 / 详情 / 更新(PATCH) / 删除
"""
import asyncio, sys, time, httpx
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from tests.e2e.base import *

PROJECT_NAME = f"E2E测试项目_{int(time.time())}"

def get_auth_headers():
    r = httpx.post(f"{API_URL}/api/auth/login", json=TEST_USER, timeout=10)
    token = r.json().get("access_token")
    return {"Authorization": f"Bearer {token}"}

async def run():
    async with async_playwright() as p:
        browser = await new_browser(p)
        _, page = await new_page(browser)
        headers = get_auth_headers()

        # ── P01 API: 创建项目 ─────────────────────────────────────
        project_id = None
        try:
            r = httpx.post(f"{API_URL}/api/projects",
                json={"name": PROJECT_NAME, "description": "E2E自动化测试项目"},
                headers=headers, timeout=10)
            assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:100]}"
            project_id = r.json().get("id")
            assert project_id
            record("P01 API创建项目", True, f"id={project_id[:8]}...")
        except Exception as e:
            record("P01 API创建项目", False, str(e))

        # ── P02 API: 获取项目列表 ─────────────────────────────────
        try:
            r = httpx.get(f"{API_URL}/api/projects", headers=headers, timeout=10)
            assert r.status_code == 200
            projects = r.json()
            assert isinstance(projects, list) and len(projects) > 0
            names = [p["name"] for p in projects]
            found = PROJECT_NAME in names
            record("P02 API项目列表包含新项目", found, f"共{len(projects)}个项目")
        except Exception as e:
            record("P02 API项目列表包含新项目", False, str(e))

        # ── P03 API: 获取项目详情 ─────────────────────────────────
        try:
            assert project_id
            r = httpx.get(f"{API_URL}/api/projects/{project_id}", headers=headers, timeout=10)
            assert r.status_code == 200
            data = r.json()
            assert data.get("name") == PROJECT_NAME
            record("P03 API获取项目详情", True, f"name={data['name']}")
        except Exception as e:
            record("P03 API获取项目详情", False, str(e))

        # ── P04 API: 更新项目 (PATCH) ─────────────────────────────
        try:
            assert project_id
            new_name = PROJECT_NAME + "_已更新"
            r = httpx.patch(f"{API_URL}/api/projects/{project_id}",
                json={"name": new_name, "description": "已更新描述"},
                headers=headers, timeout=10)
            assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:100]}"
            assert r.json().get("name") == new_name
            record("P04 API更新项目(PATCH)", True, f"新名称={new_name}")
        except Exception as e:
            record("P04 API更新项目(PATCH)", False, str(e))

        # ── P05 UI: 登录后访问boards页 ────────────────────────────
        try:
            await login(page)
            await page.goto(f"{BASE_URL}/boards", timeout=8000)
            await page.wait_for_load_state("networkidle", timeout=8000)
            path = await snap(page, "P05_boards_page")
            body = await page.inner_text("body")
            record("P05 UI boards页加载", len(body) > 100, f"{len(body)}字符", path)
        except Exception as e:
            record("P05 UI boards页加载", False, str(e))

        # ── P06 UI: 项目出现在列表 ────────────────────────────────
        try:
            await page.reload()
            await page.wait_for_load_state("networkidle", timeout=8000)
            path = await snap(page, "P06_project_in_list")
            content = await page.content()
            # 项目被更新过名称，用_已更新后缀找
            found = ("_已更新" in content) or (project_id and project_id[:8] in content)
            record("P06 UI项目出现在列表", found, "找到项目" if found else "未找到，可能路由不同", path)
        except Exception as e:
            record("P06 UI项目出现在列表", False, str(e))

        # ── P07 UI: 进入项目详情页 (boards/:id) ───────────────────
        try:
            assert project_id
            await page.goto(f"{BASE_URL}/boards/{project_id}", timeout=8000)
            await page.wait_for_load_state("networkidle", timeout=8000)
            path = await snap(page, "P07_project_detail")
            body = await page.inner_text("body")
            record("P07 UI项目详情页", len(body) > 100, f"{len(body)}字符", path)
        except Exception as e:
            record("P07 UI项目详情页", False, str(e))

        # ── P08 API: 删除项目 ─────────────────────────────────────
        try:
            assert project_id
            r = httpx.delete(f"{API_URL}/api/projects/{project_id}",
                headers=headers, timeout=10)
            assert r.status_code in [200, 204], f"HTTP {r.status_code}"
            record("P08 API删除项目", True)
        except Exception as e:
            record("P08 API删除项目", False, str(e))

        await browser.close()
        print_report("项目模块")
        save_report("项目模块")

if __name__ == "__main__":
    asyncio.run(run())
