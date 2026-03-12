#!/usr/bin/env python3
"""
E2E 浏览器测试 - Chat 模块重构验证（简化版）
"""
import asyncio
import sys
from playwright.async_api import async_playwright


BASE_URL = "http://localhost:40002"

async def main():
    """主测试函数"""
    print("="*60)
    print("🌐 E2E 浏览器测试 - Chat 模块")
    print(f"目标：{BASE_URL}")
    print("="*60)
    
    results = {}
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = await context.new_page()
        
        try:
            # 测试 1: 页面加载
            print("\n📄 测试 1: 页面加载")
            await page.goto(BASE_URL)
            await page.wait_for_load_state('networkidle')
            title = await page.title()
            print(f"   ✅ 页面标题：{title}")
            results['page_load'] = True
            
            # 等待页面渲染
            await asyncio.sleep(3)
            
            # 截图保存
            await page.screenshot(path='tests/e2e/screenshots/homepage.png', full_page=True)
            print("   ✅ 截图保存：homepage.png")
            
            # 测试 2: 检查基本元素
            print("\n🔍 测试 2: 检查基本元素")
            
            # 查找任何文本输入框
            textareas = page.locator('textarea')
            count = await textareas.count()
            print(f"   找到 {count} 个 textarea 元素")
            
            if count > 0:
                placeholder = await textareas.first.get_attribute('placeholder')
                print(f"   第一个 placeholder: {placeholder}")
                results['elements'] = True
            else:
                print("   ⚠️  未找到 textarea")
                results['elements'] = False
            
            # 测试 3: API 调用验证
            print("\n📡 测试 3: 监控网络请求")
            
            # 设置网络监听
            api_calls = []
            def handle_request(request):
                if '/api/chat' in request.url:
                    api_calls.append(request.url)
                    print(f"   📨 检测到 chat API 调用：{request.url}")
            
            page.on('request', handle_request)
            
            # 尝试触发聊天（如果有输入框）
            if count > 0:
                try:
                    textarea = textareas.first
                    await textarea.fill("你好")
                    await textarea.press('Enter')
                    print("   ✅ 已发送测试消息")
                    
                    # 等待 API 响应
                    await asyncio.sleep(5)
                    
                    if len(api_calls) > 0:
                        print(f"   ✅ 捕获到 {len(api_calls)} 个 API 调用")
                        results['api_call'] = True
                    else:
                        print("   ⚠️  未检测到 API 调用")
                        results['api_call'] = False
                        
                except Exception as e:
                    print(f"   ⚠️  发送消息失败：{e}")
                    results['api_call'] = False
            else:
                print("   ⚠️  跳过发送测试（无输入框）")
                results['api_call'] = False
            
            # 再截一张图
            await page.screenshot(path='tests/e2e/screenshots/after_interaction.png', full_page=True)
            print("   ✅ 截图保存：after_interaction.png")
            
        except Exception as e:
            print(f"\n❌ 测试异常：{e}")
            results['error'] = str(e)
            
        finally:
            await browser.close()
    
    # 总结
    print("\n" + "="*60)
    print("📊 测试结果总结")
    print("="*60)
    
    total = len([k for k in results.keys() if k != 'error'])
    passed = sum(1 for k, v in results.items() if k != 'error' and v)
    
    test_names = {
        'page_load': '页面加载',
        'elements': '元素检测',
        'api_call': 'API 调用'
    }
    
    for test_key, result in results.items():
        if test_key == 'error':
            continue
        status = "✅" if result else "❌"
        test_name = test_names.get(test_key, test_key)
        print(f"{status} {test_name}: {'通过' if result else '失败'}")
    
    if 'error' in results:
        print(f"\n⚠️  错误：{results['error']}")
    
    print(f"\n总计：{passed}/{total} 测试通过 ({passed/total*100:.1f}%)")
    print("="*60)
    
    return 0 if passed >= total * 0.6 else 1

if __name__ == "__main__":
    import os
    os.makedirs('tests/e2e/screenshots', exist_ok=True)
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
