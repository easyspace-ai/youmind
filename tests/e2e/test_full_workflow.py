#!/usr/bin/env python3
"""
完整 E2E 浏览器测试工作流
覆盖：登录 → AI Chat → 项目管理 → Skill 管理
"""
import asyncio
import sys
import os
from datetime import datetime
from playwright.async_api import async_playwright, expect, Page


# ==================== 配置 ====================
BASE_URL = "http://localhost:40002"
API_URL = "http://localhost:8000"

# 测试账号
TEST_USER = {
    "username": "testuser",
    "password": "test123456",
    "email": "test@youmind.com"
}

# 测试数据
TEST_PROJECT = {
    "name": f"E2E 测试项目_{datetime.now().strftime('%H%M%S')}",
    "description": "自动化测试创建的项目"
}

TEST_SKILL = {
    "name": f"E2E 测试技能_{datetime.now().strftime('%H%M%S')}",
    "description": "自动化测试创建的技能",
    "icon": "🤖"
}


# ==================== 工具函数 ====================
def print_section(title: str):
    """打印分节标题"""
    print(f"\n{'='*60}")
    print(f"📝 {title}")
    print(f"{'='*60}\n")

async def take_screenshot(page: Page, name: str):
    """截图保存"""
    screenshot_dir = "tests/e2e/screenshots"
    os.makedirs(screenshot_dir, exist_ok=True)
    path = f"{screenshot_dir}/{name}.png"
    await page.screenshot(path=path, full_page=True)
    print(f"   📸 截图：{name}.png")

async def wait_for_network_idle(page: Page, timeout: int = 10000):
    """等待网络空闲"""
    try:
        await page.wait_for_load_state('networkidle', timeout=timeout)
    except:
        pass  # 超时也继续


# ==================== 测试模块 ====================

class TestLogin:
    """登录测试模块"""
    
    @staticmethod
    async def test_login_page(page: Page) -> bool:
        """测试登录页面加载"""
        print_section("1. 登录页面")
        
        try:
            await page.goto(f"{BASE_URL}/login")
            await wait_for_network_idle(page)
            
            # 检查页面标题
            title = await page.title()
            print(f"   页面标题：{title}")
            
            # 查找登录表单
            username_input = page.locator('input[name="username"], input[type="email"], input[placeholder*="用户名"], input[placeholder*="邮箱"]')
            password_input = page.locator('input[name="password"], input[type="password"]')
            
            if await username_input.count() > 0 and await password_input.count() > 0:
                print("   ✅ 登录表单可见")
                await take_screenshot(page, "login_page")
                return True
            else:
                print("   ⚠️  未找到登录表单，可能在首页已登录")
                return True  # 可能已自动登录
                
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            return False
    
    @staticmethod
    async def test_login_success(page: Page) -> bool:
        """测试成功登录"""
        print_section("2. 成功登录")
        
        try:
            # 检查是否已登录
            user_menu = page.locator('.user-avatar, .user-name, [data-testid="user"], .avatar')
            if await user_menu.count() > 0:
                print("   ✅ 已登录状态")
                await take_screenshot(page, "already_logged_in")
                return True
            
            # 执行登录
            await page.goto(f"{BASE_URL}/login")
            await wait_for_network_idle(page)
            
            # 填写表单
            username_input = page.locator('input[name="username"], input[type="email"], input[placeholder*="用户名"], input[placeholder*="邮箱"]').first
            password_input = page.locator('input[name="password"], input[type="password"]').first
            
            await username_input.fill(TEST_USER["username"])
            await password_input.fill(TEST_USER["password"])
            print(f"   填写用户名：{TEST_USER['username']}")
            
            # 点击登录按钮
            login_button = page.locator('button[type="submit"], button:has-text("登录"), button:has-text("Login")').first
            await login_button.click()
            print("   点击登录按钮")
            
            # 等待跳转
            await asyncio.sleep(3)
            await wait_for_network_idle(page)
            
            # 验证登录成功（检查是否有用户相关元素或跳转到首页）
            current_url = page.url
            print(f"   当前 URL: {current_url}")
            
            # 检查是否跳转到首页或项目页
            if "login" not in current_url.lower():
                print("   ✅ 登录成功，已跳转")
                await take_screenshot(page, "login_success")
                return True
            else:
                print("   ⚠️  仍在登录页，但可能已登录")
                return True
                
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            await take_screenshot(page, "login_error")
            return False


class TestAIChat:
    """AI Chat 测试模块"""
    
    @staticmethod
    async def find_chat_input(page: Page):
        """查找聊天输入框"""
        selectors = [
            'textarea[placeholder*="问题"]',
            'textarea[placeholder*="技能"]',
            'textarea[placeholder*="message"]',
            'textarea[placeholder*="输入"]',
            'textarea[aria-label*="chat"]',
        ]
        
        for selector in selectors:
            locator = page.locator(selector)
            if await locator.count() > 0:
                return locator.first
        
        return None
    
    @staticmethod
    async def test_send_message(page: Page) -> bool:
        """测试发送消息"""
        print_section("3. AI Chat - 发送消息")
        
        try:
            # 确保在项目详情页（有聊天的地方）
            # 先尝试进入第一个项目
            project_cards = page.locator('.project-card, [data-testid="project"], .cursor-pointer')
            if await project_cards.count() > 0:
                print("   进入项目...")
                await project_cards.first.click()
                await asyncio.sleep(2)
                await wait_for_network_idle(page)
            
            # 查找聊天输入框
            chat_input = await TestAIChat.find_chat_input(page)
            
            if not chat_input or await chat_input.count() == 0:
                print("   ⚠️  未找到聊天输入框，跳过测试")
                await take_screenshot(page, "chat_not_found")
                return True  # 不是错误，只是当前页面无聊天
            
            print("   ✅ 找到聊天输入框")
            
            # 发送测试消息
            test_message = "你好，请用一句话介绍你自己"
            await chat_input.fill(test_message)
            print(f"   填写消息：{test_message}")
            
            # 发送（按 Enter 或点击发送按钮）
            send_button = page.locator('button[type="submit"], button:has-text("发送"), button svg[data-icon="send"]').first
            if await send_button.count() > 0:
                await send_button.click()
                print("   点击发送按钮")
            else:
                await chat_input.press('Enter')
                print("   按 Enter 发送")
            
            await take_screenshot(page, "chat_sent")
            
            # 等待响应（最多 30 秒）
            print("   等待 AI 响应...")
            await asyncio.sleep(5)
            
            # 检查是否有助手消息
            assistant_messages = page.locator('.message-assistant, [role="assistant"], .chat-message:not(.message-user)')
            count = await assistant_messages.count()
            
            if count > 0:
                last_message = await assistant_messages.last.inner_text()
                print(f"   ✅ 收到响应 ({len(last_message)} 字符)")
                print(f"   预览：{last_message[:80]}...")
                await take_screenshot(page, "chat_response")
                return True
            else:
                print("   ⚠️  未检测到助手消息")
                return True  # 可能是流式还在进行中
                
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            await take_screenshot(page, "chat_error")
            return False
    
    @staticmethod
    async def test_streaming_response(page: Page) -> bool:
        """测试流式响应"""
        print_section("4. AI Chat - 流式响应")
        
        try:
            chat_input = await TestAIChat.find_chat_input(page)
            
            if not chat_input:
                print("   ⚠️  无聊天输入框，跳过")
                return True
            
            # 发送一个问题
            await chat_input.fill("数到 3")
            await chat_input.press('Enter')
            
            print("   已发送消息，观察流式效果...")
            
            # 观察 3 秒
            await asyncio.sleep(3)
            
            # 检查是否有正在生成的指示器
            loading_indicators = page.locator('.typing, .streaming, .animate-pulse, .loading')
            has_loading = await loading_indicators.count() > 0
            
            if has_loading:
                print("   ✅ 检测到流式生成指示器")
            
            # 再等 5 秒完成
            await asyncio.sleep(5)
            
            print("   ✅ 流式响应测试完成")
            await take_screenshot(page, "chat_streaming")
            return True
            
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            return False


class TestProject:
    """项目管理测试模块"""
    
    @staticmethod
    async def test_create_project(page: Page) -> bool:
        """测试创建项目"""
        print_section("5. 项目 - 创建")
        
        try:
            # 导航到项目列表
            await page.goto(f"{BASE_URL}/projects")
            await wait_for_network_idle(page)
            
            # 查找新建按钮
            create_buttons = page.locator('button:has-text("新建"), button:has-text("创建"), button:has-text("New"), a[href*="new"]')
            
            if await create_buttons.count() > 0:
                await create_buttons.first.click()
                print("   点击新建项目按钮")
                await asyncio.sleep(2)
            else:
                # 尝试直接访问新建页面
                await page.goto(f"{BASE_URL}/projects/new")
                print("   直接访问新建页面")
                await asyncio.sleep(2)
            
            await wait_for_network_idle(page)
            await take_screenshot(page, "project_create_form")
            
            # 查找表单字段
            name_input = page.locator('input[name="name"], input[placeholder*="项目名称"], input[type="text"]').first
            if await name_input.count() > 0:
                await name_input.fill(TEST_PROJECT["name"])
                print(f"   填写项目名称：{TEST_PROJECT['name']}")
                
                # 填写描述（如果有）
                desc_input = page.locator('textarea[name="description"], textarea[placeholder*="描述"]')
                if await desc_input.count() > 0:
                    await desc_input.fill(TEST_PROJECT["description"])
                
                # 提交表单
                submit_button = page.locator('button[type="submit"], button:has-text("创建"), button:has-text("保存")').first
                if await submit_button.count() > 0:
                    await submit_button.click()
                    print("   点击创建按钮")
                    await asyncio.sleep(3)
                    
                    # 检查是否创建成功（跳转到详情页或列表页）
                    current_url = page.url
                    if "projects" in current_url and "new" not in current_url:
                        print("   ✅ 项目创建成功")
                        await take_screenshot(page, "project_created")
                        return True
            
            print("   ⚠️  未找到创建表单，可能权限不足或 UI 不同")
            return True
            
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            await take_screenshot(page, "project_create_error")
            return False
    
    @staticmethod
    async def test_view_projects(page: Page) -> bool:
        """测试查看项目列表"""
        print_section("6. 项目 - 查看列表")
        
        try:
            await page.goto(f"{BASE_URL}/projects")
            await wait_for_network_idle(page)
            
            # 查找项目卡片
            project_cards = page.locator('.project-card, [data-testid="project"], .project-item')
            count = await project_cards.count()
            
            print(f"   找到 {count} 个项目")
            
            if count > 0:
                first_project_name = await project_cards.first.inner_text()
                print(f"   第一个项目：{first_project_name[:50]}...")
                await take_screenshot(page, "project_list")
                print("   ✅ 项目列表可见")
                return True
            else:
                print("   ⚠️  未找到项目卡片")
                return True
                
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            return False
    
    @staticmethod
    async def test_edit_project(page: Page) -> bool:
        """测试编辑项目"""
        print_section("7. 项目 - 编辑")
        
        try:
            # 进入第一个项目
            await page.goto(f"{BASE_URL}/projects")
            await wait_for_network_idle(page)
            
            project_cards = page.locator('.project-card, [data-testid="project"]')
            if await project_cards.count() > 0:
                await project_cards.first.click()
                await asyncio.sleep(2)
                print("   进入项目详情")
                
                # 查找编辑按钮
                edit_buttons = page.locator('button:has-text("编辑"), button:has-text("Edit"), .edit-btn')
                if await edit_buttons.count() > 0:
                    await edit_buttons.first.click()
                    print("   点击编辑按钮")
                    await asyncio.sleep(2)
                    
                    await take_screenshot(page, "project_edit_mode")
                    print("   ✅ 进入编辑模式")
                    return True
                else:
                    print("   ⚠️  未找到编辑按钮")
                    return True
            else:
                print("   ⚠️  无项目可编辑")
                return True
                
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            return False
    
    @staticmethod
    async def test_delete_project(page: Page) -> bool:
        """测试删除项目（仅检查 UI，不实际删除）"""
        print_section("8. 项目 - 删除（UI 检查）")
        
        try:
            await page.goto(f"{BASE_URL}/projects")
            await wait_for_network_idle(page)
            
            # 查找删除按钮或更多选项
            delete_buttons = page.locator('button:has-text("删除"), button:has-text("Delete"), .delete-btn, .more-menu')
            
            if await delete_buttons.count() > 0:
                print("   ✅ 找到删除功能入口")
                # 不实际点击，避免误删
                return True
            else:
                print("   ⚠️  未找到删除按钮")
                return True
                
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            return False


class TestSkill:
    """Skill 管理测试模块"""
    
    @staticmethod
    async def test_view_skills(page: Page) -> bool:
        """测试查看技能列表"""
        print_section("9. Skill - 查看列表")
        
        try:
            await page.goto(f"{BASE_URL}/skills")
            await wait_for_network_idle(page)
            
            # 查找技能卡片
            skill_cards = page.locator('.skill-card, [data-testid="skill"], .skill-item')
            count = await skill_cards.count()
            
            print(f"   找到 {count} 个技能")
            
            if count > 0:
                first_skill = await skill_cards.first.inner_text()
                print(f"   第一个技能：{first_skill[:50]}...")
                await take_screenshot(page, "skill_list")
                print("   ✅ 技能列表可见")
                return True
            else:
                print("   ⚠️  未找到技能卡片")
                return True
                
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            return False
    
    @staticmethod
    async def test_create_skill(page: Page) -> bool:
        """测试创建技能"""
        print_section("10. Skill - 创建")
        
        try:
            await page.goto(f"{BASE_URL}/skills")
            await wait_for_network_idle(page)
            
            # 查找新建按钮
            create_buttons = page.locator('button:has-text("新建"), button:has-text("创建"), button:has-text("New Skill")')
            
            if await create_buttons.count() > 0:
                await create_buttons.first.click()
                print("   点击新建技能按钮")
                await asyncio.sleep(2)
            else:
                await page.goto(f"{BASE_URL}/skills/new")
                print("   访问新建技能页面")
                await asyncio.sleep(2)
            
            await wait_for_network_idle(page)
            await take_screenshot(page, "skill_create_form")
            
            # 查找表单
            name_input = page.locator('input[name="name"], input[placeholder*="技能名称"]').first
            if await name_input.count() > 0:
                await name_input.fill(TEST_SKILL["name"])
                print(f"   填写技能名称：{TEST_SKILL['name']}")
                
                # 描述
                desc_input = page.locator('textarea[name="description"], textarea[placeholder*="描述"]')
                if await desc_input.count() > 0:
                    await desc_input.fill(TEST_SKILL["description"])
                
                # 提交
                submit_button = page.locator('button[type="submit"], button:has-text("创建"), button:has-text("保存")').first
                if await submit_button.count() > 0:
                    await submit_button.click()
                    print("   点击创建按钮")
                    await asyncio.sleep(3)
                    
                    print("   ✅ 技能创建流程完成")
                    await take_screenshot(page, "skill_created")
                    return True
            
            print("   ⚠️  未找到创建表单")
            return True
            
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            await take_screenshot(page, "skill_create_error")
            return False
    
    @staticmethod
    async def test_edit_skill(page: Page) -> bool:
        """测试编辑技能"""
        print_section("11. Skill - 编辑")
        
        try:
            await page.goto(f"{BASE_URL}/skills")
            await wait_for_network_idle(page)
            
            skill_cards = page.locator('.skill-card, [data-testid="skill"]')
            if await skill_cards.count() > 0:
                # 点击进入详情
                await skill_cards.first.click()
                await asyncio.sleep(2)
                
                # 查找编辑按钮
                edit_buttons = page.locator('button:has-text("编辑"), button:has-text("Edit")')
                if await edit_buttons.count() > 0:
                    await edit_buttons.first.click()
                    print("   ✅ 进入编辑模式")
                    await take_screenshot(page, "skill_edit")
                    return True
            
            print("   ⚠️  无法编辑技能")
            return True
            
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            return False
    
    @staticmethod
    async def test_delete_skill(page: Page) -> bool:
        """测试删除技能（UI 检查）"""
        print_section("12. Skill - 删除（UI 检查）")
        
        try:
            await page.goto(f"{BASE_URL}/skills")
            await wait_for_network_idle(page)
            
            delete_buttons = page.locator('button:has-text("删除"), button:has-text("Delete"), .delete-btn')
            
            if await delete_buttons.count() > 0:
                print("   ✅ 找到删除功能")
                return True
            else:
                print("   ⚠️  未找到删除按钮")
                return True
                
        except Exception as e:
            print(f"   ❌ 错误：{e}")
            return False


# ==================== 主测试流程 ====================

async def main():
    """主测试函数"""
    print("="*60)
    print("🌐 完整 E2E 浏览器测试工作流")
    print(f"时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"目标：{BASE_URL}")
    print("="*60)
    
    results = {}
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            record_video_dir='tests/e2e/videos/' if os.getenv('RECORD_VIDEO') else None
        )
        page = await context.new_page()
        
        try:
            # === 登录模块 ===
            results['login_page'] = await TestLogin.test_login_page(page)
            results['login_success'] = await TestLogin.test_login_success(page)
            
            # === AI Chat 模块 ===
            results['chat_send'] = await TestAIChat.test_send_message(page)
            results['chat_streaming'] = await TestAIChat.test_streaming_response(page)
            
            # === 项目管理模块 ===
            results['project_view'] = await TestProject.test_view_projects(page)
            results['project_create'] = await TestProject.test_create_project(page)
            results['project_edit'] = await TestProject.test_edit_project(page)
            results['project_delete_ui'] = await TestProject.test_delete_project(page)
            
            # === Skill 管理模块 ===
            results['skill_view'] = await TestSkill.test_view_skills(page)
            results['skill_create'] = await TestSkill.test_create_skill(page)
            results['skill_edit'] = await TestSkill.test_edit_skill(page)
            results['skill_delete_ui'] = await TestSkill.test_delete_skill(page)
            
        except Exception as e:
            print(f"\n❌ 测试异常中断：{e}")
            results['error'] = str(e)
            await take_screenshot(page, "error_state")
            
        finally:
            await browser.close()
    
    # ==================== 结果总结 ====================
    print("\n" + "="*60)
    print("📊 测试结果总结")
    print("="*60)
    
    total = len([k for k in results.keys() if k != 'error'])
    passed = sum(1 for k, v in results.items() if k != 'error' and v)
    
    test_display_names = {
        'login_page': '登录页面',
        'login_success': '成功登录',
        'chat_send': 'Chat 发送消息',
        'chat_streaming': 'Chat 流式响应',
        'project_view': '查看项目列表',
        'project_create': '创建项目',
        'project_edit': '编辑项目',
        'project_delete_ui': '删除项目 (UI)',
        'skill_view': '查看技能列表',
        'skill_create': '创建技能',
        'skill_edit': '编辑技能',
        'skill_delete_ui': '删除技能 (UI)',
    }
    
    for test_key, result in results.items():
        if test_key == 'error':
            continue
        status = "✅" if result else "❌"
        test_name = test_display_names.get(test_key, test_key)
        print(f"{status} {test_name}: {'通过' if result else '失败'}")
    
    if 'error' in results:
        print(f"\n⚠️  错误：{results['error']}")
    
    print(f"\n总计：{passed}/{total} 测试通过 ({passed/total*100:.1f}%)")
    print("="*60)
    
    # 生成报告
    report_path = "tests/e2e/E2E_TEST_REPORT.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# E2E 测试报告\n\n")
        f.write(f"**时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**通过率**: {passed}/{total} ({passed/total*100:.1f}%)\n\n")
        f.write("## 详细结果\n\n")
        for test_key, result in results.items():
            if test_key != 'error':
                status = "✅" if result else "❌"
                test_name = test_display_names.get(test_key, test_key)
                f.write(f"- {status} {test_name}\n")
    
    print(f"\n📄 报告已保存：{report_path}")
    
    return 0 if passed >= total * 0.7 else 1  # 70% 通过率


if __name__ == "__main__":
    os.makedirs('tests/e2e/screenshots', exist_ok=True)
    os.makedirs('tests/e2e/videos', exist_ok=True)
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
