#!/usr/bin/env python3
"""
API 集成测试 - Chat 模块
测试重构后的 Chat API 功能
"""
import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"📝 {title}")
    print(f"{'='*60}\n")

def test_health():
    """测试健康检查"""
    print_section("1. 健康检查")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print(f"✅ 健康检查通过: {data}")
        return True
    except Exception as e:
        print(f"❌ 健康检查失败: {e}")
        return False

def test_docs():
    """测试 API 文档可访问"""
    print_section("2. API 文档")
    
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        assert response.status_code == 200
        print(f"✅ API 文档可访问 (状态码：{response.status_code})")
        return True
    except Exception as e:
        print(f"❌ API 文档访问失败: {e}")
        return False

def test_login():
    """测试登录获取 token"""
    print_section("3. 用户登录")
    
    try:
        response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "username": "testuser",
                "password": "test123456"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print(f"✅ 登录成功")
            print(f"   Token: {token[:50]}...")
            print(f"   用户：{data.get('user', {}).get('username', 'unknown')}")
            return token
        else:
            print(f"⚠️  登录失败 (状态码：{response.status_code})，尝试使用 root 用户")
            # 尝试 root 用户
            response = requests.post(
                f"{API_URL}/auth/login",
                json={
                    "username": "root",
                    "password": "root123456"
                },
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                token = data.get("access_token")
                print(f"✅ root 登录成功")
                return token
            else:
                print(f"❌ 所有登录尝试失败")
                return None
                
    except Exception as e:
        print(f"❌ 登录异常：{e}")
        return None

def test_chat_non_stream(token):
    """测试非流式聊天接口"""
    print_section("4. 非流式聊天测试")
    
    if not token:
        print("⚠️  跳过测试（无 token）")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        payload = {
            "message": "你好，请简单介绍一下你自己",
            "mode": "chat",
            "model": "qwen/qwen3.5-plus-02-15"
        }
        
        print(f"发送请求...")
        start_time = datetime.now()
        response = requests.post(
            f"{API_URL}/chat",
            json=payload,
            headers=headers,
            timeout=30
        )
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print(f"响应状态码：{response.status_code}")
        print(f"响应时间：{duration:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 聊天请求成功")
            print(f"   消息 ID: {data.get('id')}")
            print(f"   角色：{data.get('role')}")
            print(f"   内容长度：{len(data.get('content', ''))} 字符")
            print(f"   内容预览：{data.get('content', '')[:100]}...")
            return True
        else:
            print(f"❌ 聊天请求失败：{response.text}")
            return False
            
    except requests.Timeout:
        print(f"❌ 请求超时（超过 30 秒）")
        return False
    except Exception as e:
        print(f"❌ 聊天异常：{e}")
        return False

def test_chat_stream(token):
    """测试流式聊天接口"""
    print_section("5. 流式聊天测试")
    
    if not token:
        print("⚠️  跳过测试（无 token）")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        payload = {
            "message": "用一句话介绍 AI",
            "mode": "chat",
            "model": "google/gemini-3-flash-preview"
        }
        
        print(f"发送流式请求...")
        start_time = datetime.now()
        response = requests.post(
            f"{API_URL}/chat/stream",
            json=payload,
            headers=headers,
            timeout=30,
            stream=True
        )
        
        event_count = 0
        content_length = 0
        
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith('data:'):
                    event_count += 1
                    try:
                        data = json.loads(line_str[5:])
                        if data.get('type') == 'content':
                            content_length += len(data.get('value', ''))
                    except:
                        pass
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print(f"✅ 流式请求完成")
        print(f"   事件数量：{event_count}")
        print(f"   内容总长度：{content_length} 字符")
        print(f"   耗时：{duration:.2f}s")
        print(f"   平均速度：{content_length/duration:.1f} 字符/秒")
        return True
        
    except requests.Timeout:
        print(f"❌ 流式请求超时")
        return False
    except Exception as e:
        print(f"❌ 流式聊天异常：{e}")
        return False

def test_error_handling(token):
    """测试错误处理"""
    print_section("6. 错误处理测试")
    
    if not token:
        print("⚠️  跳过测试（无 token）")
        return False
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        # 测试空消息
        print("测试 1: 空消息...")
        response = requests.post(
            f"{API_URL}/chat",
            json={"message": ""},
            headers=headers,
            timeout=10
        )
        print(f"   空消息响应：{response.status_code}")
        
        # 测试无效模式
        print("测试 2: 无效模式...")
        response = requests.post(
            f"{API_URL}/chat",
            json={"message": "test", "mode": "invalid_mode"},
            headers=headers,
            timeout=10
        )
        print(f"   无效模式响应：{response.status_code}")
        
        print(f"✅ 错误处理测试完成")
        return True
        
    except Exception as e:
        print(f"❌ 错误处理测试异常：{e}")
        return False

def main():
    """主测试函数"""
    print("="*60)
    print("🧪 YouMind Chat API 集成测试")
    print(f"时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    results = {}
    
    # 运行测试
    results['health'] = test_health()
    results['docs'] = test_docs()
    token = test_login()
    results['login'] = token is not None
    
    if token:
        results['chat_non_stream'] = test_chat_non_stream(token)
        results['chat_stream'] = test_chat_stream(token)
        results['error_handling'] = test_error_handling(token)
    else:
        print("\n⚠️  跳过需要认证的测试")
        results['chat_non_stream'] = False
        results['chat_stream'] = False
        results['error_handling'] = False
    
    # 总结
    print_section("测试结果总结")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for test_name, result in results.items():
        status = "✅" if result else "❌"
        print(f"{status} {test_name}: {'通过' if result else '失败'}")
    
    print(f"\n总计：{passed}/{total} 测试通过 ({passed/total*100:.1f}%)")
    print("="*60)
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
