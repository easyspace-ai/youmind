import asyncio
import httpx

import traceback

BASE_URL = "http://localhost:40001"

TEST_USER = {
    "username": "test_agent_user",
    "email": "test_agent@example.com",
    "password": "test123456"
}

class AgentChatTester:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        self.token = None
        self.project_id = None
        
    async def close(self):
        await self.client.aclose()
        
    def auth_headers(self):
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    async def test_auth(self):
        print("\n=== Agent Chat Tester ===")
        print("1. Registering/Login...")
        resp = await self.client.post(f"{BASE_URL}/api/auth/register", json=TEST_USER)
        if resp.status_code == 400:
            print("  User exists.")
        resp = await self.client.post(
            f"{BASE_URL}/api/auth/login",
            data={"username": TEST_USER["email"], "password": TEST_USER["password"]},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        self.token = resp.json().get("access_token")
        print("  Token generated.")

    async def test_agent_error_handling(self):
        print("\n2. Testing mode='agent' error interception...")
        
        # Test 1: Create a project
        resp = await self.client.post(f"{BASE_URL}/api/projects", json={"name": "test_agent_project"}, headers=self.auth_headers())
        self.project_id = resp.json().get("id")
        
        # Test 2: Send a message in 'agent' mode
        payload = {
            "project_id": self.project_id,
            "message": "Hello Agent",
            "mode": "agent"
        }
        resp = await self.client.post(f"{BASE_URL}/api/chat", json=payload, headers=self.auth_headers())
        print(f"  Status Code: {resp.status_code}")
        try:
            print(f"  Response: {resp.json().get('content', str(resp.json()))}")
        except Exception:
            print(f"  Response Text: {resp.text}")

        # Check for streams too
        print("\n3. Testing stream mode='agent'...")
        async with self.client.stream("POST", f"{BASE_URL}/api/chat/stream", json=payload, headers=self.auth_headers()) as stream_resp:
            print(f"  Stream Status: {stream_resp.status_code}")
            async for chunk in stream_resp.aiter_text():
                print(f"  Stream Chunk: {chunk}")
        print("\nAgent resilience checks complete.")

async def main():
    tester = AgentChatTester()
    try:
        await tester.test_auth()
        if tester.token:
            await tester.test_agent_error_handling()
    finally:
        await tester.close()

if __name__ == "__main__":
    asyncio.run(main())
