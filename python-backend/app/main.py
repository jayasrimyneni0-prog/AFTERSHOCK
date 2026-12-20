from datetime import datetime, timezone
from uuid import uuid4
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import IncidentIn, IncidentOut
from .memory import retain_incident, recall_incidents
from .agent import generate_recommendation

load_dotenv()
app = FastAPI(title="AFTERSHOCK Incident Memory API", version="0.1.1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
_recent: list[dict] = []


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "hindsight_configured": bool(os.getenv("HINDSIGHT_API_KEY")),
        "groq_configured": bool(os.getenv("GROQ_API_KEY")),
    }


@app.get("/incidents")
async def incidents():
    return list(reversed(_recent[-50:]))


@app.post("/incidents/analyze", response_model=IncidentOut)
async def analyze(payload: IncidentIn):
    incident_id = payload.incident_id or "INC-" + uuid4().hex[:8].upper()
    incident = {
        "incident_id": incident_id,
        "title": payload.title,
        "service": payload.service,
        "severity": payload.severity,
        "symptoms": payload.symptoms,
        "impact": payload.impact,
        "attempted_actions": payload.attempted_actions,
        "occurred_at": datetime.now(timezone.utc).isoformat(),
    }
    content = (
        f"Incident {incident_id}. Service: {payload.service}. "
        f"Title: {payload.title}. Severity: {payload.severity}. "
        f"Symptoms: {payload.symptoms}. Impact: {payload.impact}. "
        f"Actions attempted: {payload.attempted_actions}."
    )

    memories: list[str] = []
    memory_status = "not_configured"
    try:
        # Recall before retain so the current incident cannot recall itself.
        memories = await recall_incidents(
            f"{payload.service}; {payload.symptoms}; {payload.impact}; {payload.attempted_actions}",
            limit=5,
        )
        memory_status = "recall_ok"
    except Exception as exc:
        memory_status = "recall_error:" + type(exc).__name__

    try:
        await retain_incident(content)
        memory_status += ";retain_ok"
    except Exception as exc:
        memory_status += ";retain_error:" + type(exc).__name__

    recommendation, model_status = generate_recommendation(incident, memories)
    _recent.append({**incident, "memory_status": memory_status})
    return IncidentOut(
        incident_id=incident_id,
        title=payload.title,
        service=payload.service,
        severity=payload.severity,
        retrieved_memories=memories,
        recommendation=recommendation,
        memory_status=memory_status,
        model_status=model_status,
    )
