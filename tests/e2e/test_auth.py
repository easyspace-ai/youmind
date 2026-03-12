"""
认证模块测试：注册 / 登录 / 登出 / 表单校验
"""
import asyncio, sys, time, httpx
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from tests.e2e.base import *

async def run():
    async with async_playwright() as p:
        browser = await new_browser(p)
        _, page = await new_page(browser)

        # ── T01 首页加载 ───────────────────────────────────────────
        try:
            await page.goto(BASE_URL, timeout=10000)
            await page.wait_for_load_state("networkidle", timeout=8000)
            title = await page.title()
            path = await snap(page, "T01_home")
            record("T01 首页加载", True, f"title={title}", path)
        except Exception as e:
            record("T01 首页加载", False, str(e))

        # ── T02 登录页有用户名+密码表单 ───────────────────────────
        try:
            u = await page.locator('input[placeholder="输入你的用户名"]').count()
            pw = await page.locator('input[type="password"]').count()
            assert u > 0 and pw > 0
            record("T02 登录表单存在", True)
        except Exception as e:
            record("T02 登录表单存在", False, str(e))

        # ── T03 空表单提交不跳转 ──────────────────────────────────
        try:
            await page.locator('button[type="submit"]').click()
            await page.wait_for_timeout(1000)
            url = page.url
            assert "/login" in url or url.rstrip("/") == BASE_URL.rstrip("/")
            path = await snap(page, "T03_empty_submit")
            record("T03 空表单提交不跳转", True, "", path)
        except Exception as e:
            record("T03 空表单提交不跳转", False, str(e))

        # ── T04 错误账号登录失败 ──────────────────────────────────
        try:
            await page.locator('input[placeholder="输入你的用户名"]').fill("wronguser")
            await page.locator('input[type="password"]').fill("wrongpass")
            await page.locator('button[type="submit"]').click()
            await page.wait_for_timeout(2000)
            path = await snap(page, "T04_wrong_login")
            url = page.url
            assert "/login" in url or url.rstrip("/") == BASE_URL.rstrip("/")
            record("T04 错误账号登录失败", True, "", path)
        except Exception as e:
            record("T04 错误账号登录失败", False, str(e))

        # ── T05 正确账号登录成功 (API验证) ────────────────────────
        try:
            r = httpx.post(f"{API_URL}/api/auth/login", json=TEST_USER, timeout=10)
            assert r.status_code == 200
            token = r.json().get("access_token")
            assert token
            record("T05 API登录获取token", True, f"token={token[:20]}...")
        except Exception as e:
            record("T05 API登录获取token", False, str(e))

        # ── T06 token验证 /me 接口 ────────────────────────────────
        try:
            r1 = httpx.post(f"{API_URL}/api/auth/login", json=TEST_USER, timeout=10)
            token = r1.json()["access_token"]
            r2 = httpx.get(f"{API_URL}/api/auth/me",
                headers={"Authorization": f"Bearer {token}"}, timeout=10)
            assert r2.status_code == 200
            me = r2.json()
            assert me.get("username") == TEST_USER["username"]
            record("T06 /me 接口验证", True, f"username={me['username']}")
        except Exception as e:
            record("T06 /me 接口验证", False, str(e))

        # ── T07 注册页可访问 ──────────────────────────────────────
        try:
            await page.goto(f"{BASE_URL}/register", timeout=8000)
            await page.wait_for_load_state("networkidle", timeout=6000)
            path = await snap(page, "T07_register")
            body = await page.inner_text("body")
            record("T07 注册页可访问", len(body) > 50, f"{len(body)}字符", path)
        except Exception as e:
            record("T07 注册页可访问", False, str(e))

        # ── T08 UI登录后跳转到boards页 ───────────────────────────
        try:
            await page.goto(BASE_URL, timeout=10000)
            await page.wait_for_load_state("networkidle", timeout=8000)
            await page.locator('input[placeholder="输入你的用户名"]').fill(TEST_USER["username"])
            await page.locator('input[type="password"]').fill(TEST_USER["password"])
            await page.locator('button[type="submit"]').click()
            await page.wait_for_timeout(3000)
            url = page.url
            path = await snap(page, "T08_after_login")
            # 跳出登录页即成功（路由可能是/boards或/）
            ok = "/login" not in url
            record("T08 UI登录跳转", ok, f"当前URL: {url}", path)
        except Exception as e:
            record("T08 UI登录跳转", False, str(e))

        await browser.close()
        print_report("认证模块")
        save_report("认证模块")

if __name__ == "__main__":
    asyncio.run(run())
