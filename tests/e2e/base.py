"""
YouMind E2E 测试基础库
所有测试模块共用的工具函数、常量、截图、报告
"""
import asyncio, os, json, time
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright, Page, Browser, BrowserContext

# ── 常量 ──────────────────────────────────────────────────────────────
CHROME = "/root/.cache/ms-playwright/chromium_headless_shell-1208/chrome-headless-shell-linux64/chrome-headless-shell"
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "/root/.cache/ms-playwright"

BASE_URL = os.environ.get("BASE_URL", "http://localhost:40002")
API_URL  = os.environ.get("API_URL",  "http://localhost:40001")

TEST_USER = {"username": "testuser", "password": "test123456"}
TIMESTAMP = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
SCREENSHOT_DIR = Path(f"/tmp/ym_test/{TIMESTAMP}")
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

# ── 结果收集 ─────────────────────────────────────────────────────────
results: list[dict] = []

def record(name: str, ok: bool, msg: str = "", screenshot: str = ""):
    status = "✅" if ok else "❌"
    results.append({"name": name, "ok": ok, "msg": msg, "screenshot": screenshot})
    print(f"  {status} {name}" + (f" | {msg}" if msg else ""))

# ── 截图 ─────────────────────────────────────────────────────────────
async def snap(page: Page, label: str) -> str:
    safe = label.replace(" ", "_").replace("/", "-")
    path = str(SCREENSHOT_DIR / f"{safe}.png")
    await page.screenshot(path=path, full_page=True)
    return path

# ── Browser 工厂 ──────────────────────────────────────────────────────
async def new_browser(playwright):
    return await playwright.chromium.launch(
        headless=True,
        executable_path=CHROME,
        args=["--no-sandbox", "--disable-dev-shm-usage"]
    )

async def new_page(browser: Browser) -> tuple[BrowserContext, Page]:
    ctx = await browser.new_context(viewport={"width": 1280, "height": 800})
    page = await ctx.new_page()
    js_errors = []
    page.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
    return ctx, page

# ── 登录助手 ──────────────────────────────────────────────────────────
async def login(page: Page, username=TEST_USER["username"], password=TEST_USER["password"]) -> bool:
    try:
        await page.goto(BASE_URL, timeout=10000)
        await page.wait_for_load_state("networkidle", timeout=8000)
        await page.locator('input[placeholder="输入你的用户名"]').fill(username)
        await page.locator('input[type="password"]').fill(password)
        await page.locator('button[type="submit"]').click()
        await page.wait_for_timeout(2000)
        return True
    except Exception as e:
        print(f"    登录失败: {e}")
        return False

# ── 报告生成 ──────────────────────────────────────────────────────────
def print_report(module_name: str):
    total = len(results)
    passed = sum(1 for r in results if r["ok"])
    failed = total - passed
    print(f"\n{'='*56}")
    print(f"  {module_name} 测试报告")
    print(f"  通过: {passed}/{total}  失败: {failed}")
    print(f"{'='*56}")
    for r in results:
        icon = "✅" if r["ok"] else "❌"
        print(f"  {icon} {r['name']}" + (f"\n     └─ {r['msg']}" if r['msg'] and not r['ok'] else ""))
    print(f"\n📸 截图目录: {SCREENSHOT_DIR}")

def save_report(module_name: str):
    report_path = SCREENSHOT_DIR / "report.md"
    total = len(results)
    passed = sum(1 for r in results if r["ok"])
    lines = [
        f"# YouMind E2E 测试报告 - {module_name}",
        f"**时间**: {TIMESTAMP}",
        f"**通过**: {passed}/{total}\n",
        "| 用例 | 结果 | 说明 |",
        "|------|------|------|",
    ]
    for r in results:
        icon = "✅" if r["ok"] else "❌"
        lines.append(f"| {r['name']} | {icon} | {r['msg']} |")
    report_path.write_text("\n".join(lines))
    print(f"📄 报告: {report_path}")
