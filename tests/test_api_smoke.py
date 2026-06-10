from fastapi.testclient import TestClient

from app.main import app


def test_root_route_lists_agent_endpoints() -> None:
    response = TestClient(app).get("/")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "running"
    assert payload["routes"]["agent_ui"] == "/agent/input"
    assert payload["routes"]["article_draft"] == "/agent/articles/draft"
    assert payload["routes"]["extract_images"] == "/agent/images/extract"
