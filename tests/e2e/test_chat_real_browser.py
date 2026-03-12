"""
AI 对话全链路 UI 自动化测试 (Real Browser E2E)
完全模拟真实用户在浏览器中的点击、输入和页面跳转交互。
覆盖：登录 -> 创建新项目 -> 建立对话 -> 验证AI聊天上下文
"""
import asyncio, sys, time, os
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0])
from tests.e2e.base import *

async def run():
    async with async_playwright() as p:
        browser = await new_browser(p)
        _, page = await new_page(browser)
        
        print("\n⏳ [1/5] 开始执行 UI 登录...")
        # 1. 登录
        await login(page)
        await page.goto(BASE_URL, timeout=15000)
        await page.wait_for_load_state("networkidle", timeout=10000)
        record("UI 登录跳转", True, f"跳转到: {page.url}")

        print("⏳ [2/5] 创建测试用项目...")
        # 2. 点击进入新建项目页面
        await page.locator('a[href="/boards/new"], a:has-text("新建项目")').first.click()
        await page.wait_for_url("**/boards/new", timeout=8000)
        await page.wait_for_load_state("networkidle")
        
        # 输入项目名称并创建
        project_name = f"UI_E2E_测试项目_{int(time.time())}"
        await page.locator('input[placeholder*="例"]').first.fill(project_name)
        await page.locator('button:has-text("创建项目")').click()
        
        # 等待路由跳转到具体的项目页面 /boards/<id>
        try:
            # 排除 /boards/new
            await page.wait_for_url(lambda url: "/boards/" in url and not url.endswith("new"), timeout=10000)
            # 等待网络空闲和聊天UI渲染
            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(2000)
            record("UI 创建并进入项目", True, f"成功进入项目页: {page.url}")
        except Exception as e:
            await snap(page, "error_create_project")
            record("UI 创建并进入项目", False, str(e))
            return
            
        print("⏳ [3/5] 发起第一轮 AI 对话 (等待模型思考)...")
        # 3. 第一轮对话交互
        ta = page.locator("textarea").first
        await ta.click()
        await ta.type("你好，请记住我的口令是 8333596912", delay=50) # 模拟真实打字
        await page.wait_for_timeout(500)
        await ta.press("Enter")
        
        # 监控页面，等待AI消息出现
        ai_replied = False
        prev_text = await page.inner_text("body")
        for i in range(20):
             await page.wait_for_timeout(1000)
             # 检查是否还有 spin 转圈动画
             is_spinning = await page.locator("[class*='animate-spin']").count() > 0
             cur_text = await page.inner_text("body")
             # 如果动画停了且内容比之前多了，说明AI回复完毕
             if not is_spinning and len(cur_text) > len(prev_text) + 10:
                 ai_replied = True
                 break
        
        await snap(page, "UI_Chat_Turn_1")
        record("UI 第一轮对话", ai_replied, "AI 已回复内容")
        
        print("⏳ [4/5] 发起第二轮 AI 对话 (验证上下文记忆)...")
        # 4. 第二轮对话交互 (测试多轮上下文)
        await ta.click()
        await ta.type("我刚刚说的口令是什么？只回答数字", delay=50)
        await page.wait_for_timeout(500)
        prev_text = await page.inner_text("body")
        await ta.press("Enter")
        
        # 监控页面，提取AI最终回复
        history_passed = False
        ai_response_text = ""
        for i in range(20):
             await page.wait_for_timeout(1000)
             is_spinning = await page.locator("[class*='animate-spin']").count() > 0
             cur_text = await page.inner_text("body")
             if not is_spinning and len(cur_text) > len(prev_text) + 10:
                 # 获取所有散文里的文本 (对话框内容)
                 prose_msgs = await page.evaluate("""() => {
                     return Array.from(document.querySelectorAll('.prose, [class*="prose"]'))
                         .map(d => d.innerText)
                         .filter(t => t.length > 0);
                 }""")
                 if len(prose_msgs) > 0:
                     ai_response_text = prose_msgs[-1]
                     if "8333596912" in ai_response_text:
                         history_passed = True
                 break
                 
        await snap(page, "UI_Chat_Turn_2")
        record("UI 多轮上下文连贯", history_passed, f"AI回答: {ai_response_text[:30]}")
        
        print("⏳ [5/5] 收尾，测试完成。")
        await browser.close()
        
        # 打印局部报告
        print_report("真实浏览器 E2E (UI 自动化)")
        save_report("真实浏览器 E2E")

if __name__ == "__main__":
    asyncio.run(run())
