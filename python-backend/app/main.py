import asyncio
import os
from datetime import datetime, timezone
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .agent import generate_recommendation
from .memory import recall_incidents, retain_incident
from .models import IncidentIn, IncidentOut

load_dotenv()
app = FastAPI(title="AFTERSHOCK Incident Memory API", version="0.1.2")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
_recent: list[dict] = []


@app.get("/health")
async def health():
    # This reports whether credentials are present, not whether remote auth succeeded.
    return {
        "status": "ok",
        "hindsight_configured": bool(os.getenv("HINDSIGHT_API_KEY")),
        "groq_configured": bool(os.getenv("GROQ_API_KEY")),
    }


@app.get("/incidents")
async def incidents():
    """Return recent process-local demo records. Hindsight stores persistent memory."""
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
    memory_text = (
        f"Incident {incident_id}. Service: {payload.service}. "
        f"Title: {payload.title}. Severity: {payload.severity}. "
        f"Symptoms: {payload.symptoms}. Impact: {payload.impact}. "
        f"Actions attempted: {payload.attempted_actions}."
    )

    memories: list[str] = []
    memory_status = "not_configured"

    # Recall first so the current report cannot appear as its own prior incident.
    try:
        memories = await recall_incidents(
            f"Service: {payload.service}. Symptoms: {payload.symptoms}. "
            f"Impact: {payload.impact}. Previous actions: {payload.attempted_actions}",
            limit=5,
        )
        memory_status = "recall_ok"
    except Exception as exc:
        memory_status = "recall_error:" + type(exc).__name__

    try:
        await retain_incident(memory_text)
        memory_status += ";retain_ok"
    except Exception as exc:
        memory_status += ";retain_error:" + type(exc).__name__

    recommendation, model_status = await asyncio.to_thread(
        generate_recommendation, incident, memories
    )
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
