from fastapi.testclient import TestClient

from cyber_triage_agent.web import app


client = TestClient(app)


def test_health_and_ready_endpoints():
    health = client.get("/api/healthz")
    ready = client.get("/api/readyz")

    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert ready.status_code == 200
    assert ready.json()["status"] == "ready"


def test_triage_api_returns_result(monkeypatch):
    monkeypatch.delenv("QWEN_BASE_URL", raising=False)
    response = client.post(
        "/api/triage",
        json={
            "id": "api-test",
            "title": "Cloud access key changed IAM role",
            "description": "New access key used from unusual ASN and changed an IAM policy.",
            "source": "Cloud SIEM",
            "asset": "AWS production",
            "observables": ["new access key", "iam:PutRolePolicy"],
            "user": "ci-prod",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["severity"] == "high"
    assert body["category"] == "cloud"
    assert body["immediate_actions"]
