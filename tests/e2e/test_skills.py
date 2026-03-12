"""
Skill 模块测试：列表 / 安装 / 卸载 / 个人技能创建(PATCH删除)
"""
import asyncio, sys, httpx
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from tests.e2e.base import *

def get_auth_headers():
    r = httpx.post(f"{API_URL}/api/auth/login", json=TEST_USER, timeout=10)
    return {"Authorization": f"Bearer {r.json()['access_token']}"}

async def run():
    async with async_playwright() as p:
        browser = await new_browser(p)
        _, page = await new_page(browser)
        headers = get_auth_headers()

        # ── S01 API: 获取推荐技能列表 ─────────────────────────────
        try:
            r = httpx.get(f"{API_URL}/api/skills/recommended", headers=headers, timeout=10)
            assert r.status_code == 200
            skills = r.json()
            assert isinstance(skills, list)
            record("S01 API获取推荐技能", True, f"共{len(skills)}个")
        except Exception as e:
            record("S01 API获取推荐技能", False, str(e))

        # ── S02 API: 获取已安装技能 ───────────────────────────────
        installed_skill_id = None
        try:
            r = httpx.get(f"{API_URL}/api/skills/installed", headers=headers, timeout=10)
            assert r.status_code == 200
            installed = r.json()
            assert isinstance(installed, list)
            if installed:
                installed_skill_id = installed[0]["id"]
            record("S02 API获取已安装技能", True, f"共{len(installed)}个")
        except Exception as e:
            record("S02 API获取已安装技能", False, str(e))

        # ── S03 API: 卸载技能 ─────────────────────────────────────
        try:
            assert installed_skill_id, "无已安装技能可卸载"
            r = httpx.post(f"{API_URL}/api/skills/{installed_skill_id}/uninstall",
                headers=headers, timeout=10)
            assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:100]}"
            record("S03 API卸载技能", True, f"skill_id={installed_skill_id[:8]}...")
        except Exception as e:
            record("S03 API卸载技能", False, str(e))

        # ── S04 API: 重新安装技能 ─────────────────────────────────
        try:
            assert installed_skill_id
            r = httpx.post(f"{API_URL}/api/skills/{installed_skill_id}/install",
                headers=headers, timeout=10)
            assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:100]}"
            record("S04 API重新安装技能", True)
        except Exception as e:
            record("S04 API重新安装技能", False, str(e))

        # ── S05 API: 创建个人技能 ─────────────────────────────────
        personal_skill_id = None
        try:
            r = httpx.post(f"{API_URL}/api/skills",
                json={"name": "E2E测试技能", "description": "自动化测试用", "category": "learn", "icon": "🧪"},
                headers=headers, timeout=10)
            assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:200]}"
            personal_skill_id = r.json().get("id")
            record("S05 API创建个人技能", True, f"id={personal_skill_id}")
        except Exception as e:
            record("S05 API创建个人技能", False, str(e))

        # ── S06 API: 删除个人技能 ─────────────────────────────────
        try:
            assert personal_skill_id, "无个人技能可删除"
            r = httpx.delete(f"{API_URL}/api/skills/{personal_skill_id}",
                headers=headers, timeout=10)
            assert r.status_code in [200, 204], f"HTTP {r.status_code}: {r.text[:100]}"
            record("S06 API删除个人技能", True)
        except Exception as e:
            record("S06 API删除个人技能", False, str(e))

        # ── S07 UI: 登录后访问skills页 ───────────────────────────
        try:
            await login(page)
            await page.goto(f"{BASE_URL}/skills", timeout=8000)
            await page.wait_for_load_state("networkidle", timeout=8000)
            path = await snap(page, "S07_skills_page")
            body = await page.inner_text("body")
            record("S07 UI Skills页加载", len(body) > 100, f"{len(body)}字符", path)
        except Exception as e:
            record("S07 UI Skills页加载", False, str(e))

        # ── S08 UI: 技能卡片渲染 ──────────────────────────────────
        try:
            await page.wait_for_timeout(1000)
            path = await snap(page, "S08_skill_cards")
            # 检查页面有实质内容（技能名称）
            content = await page.content()
            has_skills = "研究" in content or "写作" in content or "技能" in content
            record("S08 UI技能内容渲染", has_skills, "有技能内容" if has_skills else "无技能内容", path)
        except Exception as e:
            record("S08 UI技能内容渲染", False, str(e))

        await browser.close()
        print_report("Skill模块")
        save_report("Skill模块")

if __name__ == "__main__":
    asyncio.run(run())
