"""
Token 计费系统 API 测试脚本

运行方式：
cd /root/.openclaw/workspace/youmind-project/backend
source venv/bin/activate
python tests/test_token_billing.py
"""
import asyncio
import httpx
import json

BASE_URL = "http://localhost:40001"

# 测试用户凭据
TEST_USER = {
    "username": "test_billing_user",
    "email": "test_billing@example.com", 
    "password": "test123456"
}


class TokenBillingAPITester:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        self.token = None
        self.user_id = None
        
    async def close(self):
        await self.client.aclose()
    
    def auth_headers(self):
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}
    
    async def test_register_and_login(self):
        """测试注册和登录"""
        print("\n🔐 测试用户注册和登录...")
        
        # 尝试注册
        resp = await self.client.post(
            f"{BASE_URL}/api/auth/register",
            json=TEST_USER
        )
        
        if resp.status_code == 400:
            print("  用户已存在，直接登录")
        elif resp.status_code == 200:
            print("  ✅ 注册成功")
        else:
            print(f"  ⚠️ 注册响应: {resp.status_code} - {resp.text}")
        
        # 登录
        resp = await self.client.post(
            f"{BASE_URL}/api/auth/login",
            data={
                "username": TEST_USER["username"],
                "password": TEST_USER["password"]
            }
        )
        
        if resp.status_code != 200:
            print(f"  ❌ 登录失败: {resp.text}")
            return False
        
        data = resp.json()
        self.token = data["access_token"]
        print("  ✅ 登录成功")
        return True
    
    async def test_get_balance(self):
        """测试获取余额"""
        print("\n💰 测试获取余额...")
        
        resp = await self.client.get(
            f"{BASE_URL}/api/user/balance",
            headers=self.auth_headers()
        )
        
        if resp.status_code != 200:
            print(f"  ❌ 获取余额失败: {resp.text}")
            return None
        
        data = resp.json()
        print(f"  ✅ 余额: {data['balance']} 积分")
        print(f"     已用: {data['used']} 积分")
        print(f"     计划: {data['plan']}")
        print(f"     约合: ¥{data['estimated_cny']}")
        return data
    
    async def test_get_pricing(self):
        """测试获取模型定价"""
        print("\n📊 测试获取模型定价...")
        
        resp = await self.client.get(
            f"{BASE_URL}/api/user/pricing"
        )
        
        if resp.status_code != 200:
            print(f"  ❌ 获取定价失败: {resp.text}")
            return None
        
        data = resp.json()
        print(f"  ✅ 共 {len(data)} 个模型")
        
        # 显示部分模型定价
        for model in data[:5]:
            print(f"     - {model['model_name']}: 输入 ${model['prompt_price_per_million']}/M, 输出 ${model['completion_price_per_million']}/M")
        
        return data
    
    async def test_estimate_cost(self):
        """测试预估消耗"""
        print("\n🔢 测试预估消耗...")
        
        test_cases = [
            {"prompt_tokens": 1000, "completion_tokens": 500, "model_id": "qwen/qwen3.5-plus-02-15"},
            {"prompt_tokens": 5000, "completion_tokens": 2000, "model_id": "z-ai/glm-5"},
            {"prompt_tokens": 10000, "completion_tokens": 5000, "model_id": "anthropic/claude-sonnet-4.6"},
        ]
        
        for case in test_cases:
            try:
                resp = await self.client.get(
                    f"{BASE_URL}/api/user/estimate",
                    params=case,
                    headers=self.auth_headers()
                )
                
                if resp.status_code != 200:
                    print(f"  ❌ 预估失败: {resp.status_code} - {resp.text[:200]}")
                    continue
                
                data = resp.json()
                print(f"  ✅ {data['model_name']}")
                print(f"     输入: {data['prompt_tokens']} tokens")
                print(f"     输出: {data['completion_tokens']} tokens")
                print(f"     预估消耗: {data['estimated_credits']} 积分 (¥{data['estimated_cny']})")
            except Exception as e:
                print(f"  ⚠️ 预估异常: {e}")
        
        return True
    
    async def test_recharge(self):
        """测试充值"""
        print("\n💳 测试充值...")
        
        resp = await self.client.post(
            f"{BASE_URL}/api/user/recharge",
            params={"amount": 1000, "reason": "test_recharge"},
            headers=self.auth_headers()
        )
        
        if resp.status_code != 200:
            print(f"  ❌ 充值失败: {resp.text}")
            return None
        
        data = resp.json()
        print(f"  ✅ 充值成功: +{data['credits_added']} 积分")
        print(f"     当前余额: {data['balance_after']} 积分")
        return data
    
    async def test_get_usage(self):
        """测试获取消费记录"""
        print("\n📋 测试获取消费记录...")
        
        resp = await self.client.get(
            f"{BASE_URL}/api/user/usage",
            params={"limit": 10},
            headers=self.auth_headers()
        )
        
        if resp.status_code != 200:
            print(f"  ❌ 获取记录失败: {resp.text}")
            return None
        
        data = resp.json()
        print(f"  ✅ 总消耗: {data['total_credits_used']} 积分")
        print(f"     总输入 tokens: {data['total_prompt_tokens']}")
        print(f"     总输出 tokens: {data['total_completion_tokens']}")
        print(f"     交易记录数: {len(data['transactions'])}")
        
        # 显示最近几条记录
        for t in data['transactions'][:3]:
            print(f"     - {t['reason']}: {t['amount']} 积分, model={t.get('model_id', 'N/A')}")
        
        return data
    
    async def test_chat_with_billing(self):
        """测试聊天并验证计费"""
        print("\n💬 测试聊天计费...")
        
        # 先获取当前余额
        balance_before = await self.test_get_balance()
        if not balance_before:
            return
        
        # 发送聊天
        resp = await self.client.post(
            f"{BASE_URL}/api/chat",
            json={
                "message": "你好，请简单介绍一下你自己",
                "mode": "chat"
            },
            headers=self.auth_headers()
        )
        
        if resp.status_code == 402:
            print("  ⚠️ 余额不足，先充值")
            await self.test_recharge()
            # 重新发送
            resp = await self.client.post(
                f"{BASE_URL}/api/chat",
                json={"message": "你好", "mode": "chat"},
                headers=self.auth_headers()
            )
        
        if resp.status_code != 200:
            print(f"  ❌ 聊天失败: {resp.status_code} - {resp.text}")
            return
        
        data = resp.json()
        print(f"  ✅ 聊天成功")
        print(f"     回复: {data['content'][:100]}...")
        
        # 再次获取余额，对比
        balance_after = await self.test_get_balance()
        if balance_after:
            diff = balance_before['balance'] - balance_after['balance']
            print(f"  📉 消耗积分: {diff}")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("=" * 60)
        print("🧪 Token 计费系统 API 测试")
        print("=" * 60)
        
        try:
            # 1. 注册登录
            if not await self.test_register_and_login():
                return
            
            # 2. 获取模型定价
            await self.test_get_pricing()
            
            # 3. 预估消耗
            await self.test_estimate_cost()
            
            # 4. 充值
            await self.test_recharge()
            
            # 5. 获取余额
            await self.test_get_balance()
            
            # 6. 聊天计费（可选，需要 AI 服务）
            # await self.test_chat_with_billing()
            
            # 7. 查看消费记录
            await self.test_get_usage()
            
            print("\n" + "=" * 60)
            print("✅ 所有测试完成！")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n❌ 测试出错: {e}")
            import traceback
            traceback.print_exc()


async def main():
    tester = TokenBillingAPITester()
    try:
        await tester.run_all_tests()
    finally:
        await tester.close()


if __name__ == "__main__":
    asyncio.run(main())
