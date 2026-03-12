import requests
import json
from api_test_chat import test_health, test_login, API_URL

def test_crud():
    print("Testing CRUD...")
    token = test_login()
    if not token:
        print("Login failed")
        return False

    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create Session
    res = requests.post(f"{API_URL}/projects", json={"name": "Test Link Session"}, headers=headers)
    assert res.status_code == 200, res.text
    project_id = res.json()["id"]
    print(f"Created session {project_id}")

    # 2. Update Session
    res = requests.patch(f"{API_URL}/projects/{project_id}", json={"name": "Updated Test Session"}, headers=headers)
    assert res.status_code == 200
    print(f"Updated session {project_id}")

    # 3. Create Link
    res = requests.post(f"{API_URL}/projects/{project_id}/resources", json={
        "type": "link",
        "name": "Baidu Link",
        "url": "https://www.baidu.com"
    }, headers=headers)
    assert res.status_code == 200, res.text
    link_id = res.json()["id"]
    print(f"Created link {link_id}")

    # 4. Get Links
    res = requests.get(f"{API_URL}/projects/{project_id}/resources?resource_type=link", headers=headers)
    assert res.status_code == 200, res.text
    assert len(res.json()) >= 1
    print("Fetched links successfully")

    # 5. Delete Link
    res = requests.delete(f"{API_URL}/projects/{project_id}/resources/{link_id}", headers=headers)
    assert res.status_code == 200, res.text
    print("Deleted link successfully")

    # 6. Delete Session
    res = requests.delete(f"{API_URL}/projects/{project_id}", headers=headers)
    assert res.status_code == 200, res.text
    print("Deleted session successfully")
    
    print("All CRUD testing passed!")

if __name__ == "__main__":
    if test_health():
        test_crud()
