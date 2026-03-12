import asyncio
import httpx
import os

async def main():
    print("=== YouMind API Integration Tests ===")
    async with httpx.AsyncClient(timeout=30) as client:
        # 1. Login Test
        login_res = await client.post("http://127.0.0.1:40002/api/auth/login", data={"username":"root","password":"1234"})
        print(f"[TEST] Login (root:1234) -> {login_res.status_code}")
        if login_res.status_code != 200:
            return
        token = login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Get User Info
        me_res = await client.get("http://127.0.0.1:40002/api/auth/me", headers=headers)
        print(f"[TEST] /api/auth/me -> {me_res.status_code}, User: {me_res.json().get('username')}, Balance: {me_res.json().get('credits_balance')}")

        # 3. Create a temp project
        proj_res = await client.post("http://127.0.0.1:40002/api/projects", headers=headers, json={"name": "Integration Test Env"})
        if proj_res.status_code != 200:
            print("Failed to create project")
            return
        proj_id = proj_res.json()["id"]
        print(f"[TEST] Create Project ({proj_id}) -> {proj_res.status_code}")

        # 4. Test invalid upload formats (.exe)
        with open("fake.exe", "wb") as f:
            f.write(b"not an exe")
        
        with open("fake.exe", "rb") as f:
            files = {"file": ("fake.exe", f, "application/octet-stream")}
            up_res = await client.post(f"http://127.0.0.1:40002/api/projects/{proj_id}/upload", headers=headers, files=files)
            print(f"[TEST] Invalid Format Upload (.exe) -> Status: {up_res.status_code} (Expected 400), Response: {up_res.text.strip()}")

        os.remove("fake.exe")

        # 5. Test valid upload format (.txt)
        with open("fake.txt", "w") as f:
            f.write("test content")
        
        with open("fake.txt", "rb") as f:
            files = {"file": ("fake.txt", f, "text/plain")}
            up_res = await client.post(f"http://127.0.0.1:40002/api/projects/{proj_id}/upload", headers=headers, files=files)
            print(f"[TEST] Valid Format Upload (.txt) -> Status: {up_res.status_code} (Expected 200)")

        os.remove("fake.txt")

        # 6. Test Stream API with invalid mode (mode=agent reset to chat)
        print("[TEST] Stream API with Mode 'agent' (Fallback Test)...")
        error_req = {"message": "hello, are you fallback to chat?", "project_id": proj_id, "mode": "agent"}
        async with client.stream(
            "POST", 
            "http://127.0.0.1:40002/api/chat/stream", 
            headers=headers,
            json=error_req
        ) as response:
            print(f"       -> Stream HTTP Status: {response.status_code} (Expected 200)")
            chunks = []
            async for chunk in response.aiter_text():
                 chunks.append(chunk)
            print(f"       -> Stream Output Excerpt: {repr(''.join(chunks)[:50])}")

        # 7. Check if billing updated
        me_res2 = await client.get("http://127.0.0.1:40002/api/auth/me", headers=headers)
        print(f"[TEST] /api/auth/me (Post-Billing) -> Balance: {me_res2.json().get('credits_balance')}")
        
    print("=== All Integration Tests Completed ===")

if __name__ == "__main__":
    asyncio.run(main())
