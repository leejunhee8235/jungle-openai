import os

os.environ["ADMIN_EMAILS"] = '["admin@example.com"]'

from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app
from app.seed import seed


client = TestClient(app)


def setup_module() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed()


def login(email: str = "demo@example.com") -> str:
    response = client.post("/auth/login", json={"email": email, "password": "password"})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_auth_quiz_favorite_attempt_and_admin_flow() -> None:
    token = login()
    headers = {"Authorization": f"Bearer {token}"}

    quiz_payload = {
        "title": "Jungle Rivers",
        "description": "Water systems in tropical forests.",
        "category": "Science",
        "difficulty": "easy",
        "tags": ["water"],
        "questions": [
            {
                "prompt": "What carries nutrients across a rainforest floodplain?",
                "correct_answer": "River",
                "explanation": "Rivers move water, sediment, and nutrients.",
                "options": [{"text": "River", "is_correct": True}, {"text": "Desert", "is_correct": False}],
            }
        ],
    }
    created = client.post("/quizzes", json=quiz_payload, headers=headers)
    assert created.status_code == 200
    quiz_id = created.json()["id"]
    question_id = created.json()["questions"][0]["id"]

    listed = client.get("/quizzes", params={"q": "Rivers"})
    assert listed.status_code == 200
    assert any(quiz["id"] == quiz_id for quiz in listed.json())

    favorite = client.post(f"/favorites/{quiz_id}", headers=headers)
    assert favorite.status_code == 200
    assert client.get("/favorites", headers=headers).json()[0]["id"] == quiz_id

    report = client.post(f"/quizzes/{quiz_id}/report", json={"reason": "The explanation needs review."}, headers=headers)
    assert report.status_code == 200

    attempt = client.post(f"/quizzes/{quiz_id}/submit", json={"answers": [{"question_id": question_id, "answer": "River"}]}, headers=headers)
    assert attempt.status_code == 200
    assert attempt.json()["score"] == 100

    admin_headers = {"Authorization": f"Bearer {login('admin@example.com')}"}
    assert client.get("/admin/stats", headers=admin_headers).status_code == 200
    reports = client.get("/admin/reports", headers=admin_headers)
    assert reports.status_code == 200
    report_id = reports.json()[0]["id"]
    assert reports.json()[0]["quiz_title"] == "Jungle Rivers"
    assert client.patch(f"/admin/reports/{report_id}", params={"status": "resolved"}, headers=admin_headers).status_code == 200

    users = client.get("/admin/users", headers=admin_headers)
    assert users.status_code == 200
    demo_user_id = next(user["id"] for user in users.json() if user["email"] == "demo@example.com")
    role_update = client.patch(f"/admin/users/{demo_user_id}", params={"role": "admin"}, headers=admin_headers)
    assert role_update.status_code == 200
    assert role_update.json()["role"] == "admin"

    quiz_update = client.patch(f"/admin/quizzes/{quiz_id}", params={"status": "archived"}, headers=admin_headers)
    assert quiz_update.status_code == 200
    assert quiz_update.json()["status"] == "archived"

    issue = client.post("/admin/improvement-requests", json={"request": "Make quiz search filters more granular.", "priority": "medium"}, headers=admin_headers)
    assert issue.status_code == 200
    assert "acceptance_criteria" in issue.json()["issue_spec"]


def test_ai_without_key_returns_clear_error() -> None:
    token = login()
    response = client.post(
        "/ai/quizzes/draft",
        json={"topic": "Ecology", "difficulty": "easy", "count": 1, "question_type": "multiple_choice"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 503
    assert "OPENAI_API_KEY" in response.json()["detail"]
