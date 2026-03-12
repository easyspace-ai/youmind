import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_session_crud(client: AsyncClient, test_user_token: str):
    headers = {"Authorization": f"Bearer {test_user_token}"}
    
    # 1. Create a session (Project)
    create_res = await client.post("/api/projects", json={
        "name": "Test CRUD Session",
        "description": "Session for testing"
    }, headers=headers)
    assert create_res.status_code == 200
    project_id = create_res.json()["id"]
    assert create_res.json()["name"] == "Test CRUD Session"

    # 2. Read the session list
    list_res = await client.get("/api/projects", headers=headers)
    assert list_res.status_code == 200
    assert any(p["id"] == project_id for p in list_res.json())

    # 3. Update the session
    update_res = await client.patch(f"/api/projects/{project_id}", json={
        "name": "Updated CRUD Session"
    }, headers=headers)
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "Updated CRUD Session"

    # 4. Create a link (Resource) inside the session
    link_res = await client.post(f"/api/projects/{project_id}/resources", json={
        "type": "link",
        "name": "My External Link",
        "url": "https://example.com"
    }, headers=headers)
    assert link_res.status_code == 200
    resource_id = link_res.json()["id"]
    assert link_res.json()["name"] == "My External Link"

    # 5. Read links
    get_links = await client.get(f"/api/projects/{project_id}/resources?resource_type=link", headers=headers)
    assert get_links.status_code == 200
    assert len(get_links.json()) == 1
    assert get_links.json()[0]["id"] == resource_id

    # 6. Update link
    update_link = await client.patch(f"/api/projects/{project_id}/resources/{resource_id}", json={
        "name": "Updated Link"
    }, headers=headers)
    assert update_link.status_code == 200
    assert update_link.json()["name"] == "Updated Link"

    # 7. Delete link
    delete_link = await client.delete(f"/api/projects/{project_id}/resources/{resource_id}", headers=headers)
    assert delete_link.status_code == 200

    # 8. Delete session
    delete_proj = await client.delete(f"/api/projects/{project_id}", headers=headers)
    assert delete_proj.status_code == 200

    # 9. Verify deletion
    verify_res = await client.get(f"/api/projects/{project_id}", headers=headers)
    assert verify_res.status_code == 404
