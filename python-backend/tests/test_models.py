from fastapi.testclient import TestClient

import app.main as main
from app.agent import _normalize_model_text
from app.models import IncidentIn

client = TestClient(main.app)


def test_incident_validation():
    item = IncidentIn(
        title="Connection pool exhausted",
        service="payments-api",
        severity="high",
        symptoms="Requests time out waiting for database connections",
    )
    assert item.service == "payments-api"
    assert item.severity == "high"


def test_model_output_normalization():
    raw = r"**Known facts**\n- \*Restart\* only helped temporarily"
    assert _normalize_model_text(raw) == (
        "**Known facts**\n- *Restart* only helped temporarily"
    )


def test_analyze_recalls_before_retaining_and_generates_brief(monkeypatch):
    events = []
    prior_memory = (
        "Earlier payments-api incident: application restart restored service "
        "temporarily but did not resolve connection-pool exhaustion."
    )

    async def fake_recall(query: str, limit: int = 5):
        events.append("recall")
        assert "payments-api" in query
        return [prior_memory]

    async def fake_retain(content: str):
        events.append("retain")
        assert "Database connection pool exhausted" in content

    def fake_generate(incident: dict, memories: list[str]):
        events.append("generate")
        assert incident["service"] == "payments-api"
        assert memories == [prior_memory]
        return (
            "Prior restart only helped temporarily. Inspect pool metrics and "
            "database connection limits before considering another restart.",
            "configured",
        )

    monkeypatch.setattr(main, "recall_incidents", fake_recall)
    monkeypatch.setattr(main, "retain_incident", fake_retain)
    monkeypatch.setattr(main, "generate_recommendation", fake_generate)
    main._recent.clear()

    response = client.post(
        "/incidents/analyze",
        json={
            "title": "Database connection pool exhausted",
            "service": "payments-api",
            "severity": "high",
            "symptoms": "Requests time out while waiting for database connections.",
            "impact": "Payment requests are delayed.",
            "attempted_actions": "Application restart restored service temporarily.",
        },
    )

    assert response.status_code == 200
    result = response.json()
    assert result["incident_id"].startswith("INC-")
    assert result["memory_status"] == "recall_ok;retain_ok"
    assert result["model_status"] == "configured"
    assert result["retrieved_memories"] == [prior_memory]
    assert "temporarily" in result["recommendation"]
    assert events == ["recall", "retain", "generate"]


def test_analyze_rejects_invalid_severity():
    response = client.post(
        "/incidents/analyze",
        json={
            "title": "Database connection pool exhausted",
            "service": "payments-api",
            "severity": "urgent",
            "symptoms": "Requests time out while waiting for database connections.",
        },
    )

    assert response.status_code == 422


def test_health_reports_credential_presence(monkeypatch):
    monkeypatch.setenv("HINDSIGHT_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "hindsight_configured": True,
        "groq_configured": True,
    }
