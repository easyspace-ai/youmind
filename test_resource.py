import requests

from tests.api_test_chat import test_health, test_login, API_URL

token = test_login()
headers = {"Authorization": f"Bearer {token}"}

res = requests.post(f"{API_URL}/projects", json={"name": "Test Project"}, headers=headers)
p_id = res.json()["id"]

print("Created project:", p_id)

res2 = requests.post(f"{API_URL}/projects/{p_id}/resources", json={"type": "note", "name": "my note", "content": "hi"}, headers=headers)
print("Created resource:", res2.status_code, res2.json())

res3 = requests.get(f"{API_URL}/projects/{p_id}/resources", headers=headers)
print("Get resources:", res3.status_code, res3.json())
