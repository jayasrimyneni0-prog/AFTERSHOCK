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
app = FastAPI(title='AFTERSHOCK Incident Memory API', version='0.1.0')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:8080'], allow_methods=['GET','POST'], allow_headers=['*'])
_recent = []

@app.get('/health')
async def health():
    return {'status':'ok', 'hindsight_configured':bool(os.getenv('HINDSIGHT_API_URL') and os.getenv('HINDSIGHT_API_KEY')), 'groq_configured':bool(os.getenv('GROQ_API_KEY'))}

@app.get('/incidents')
async def incidents():
    return list(reversed(_recent[-50:]))

@app.post('/incidents/analyze', response_model=IncidentOut)
async def analyze(payload: IncidentIn):
    iid = payload.incident_id or 'INC-' + uuid4().hex[:8].upper()
    incident = {'incident_id':iid,'title':payload.title,'service':payload.service,'severity':payload.severity,'symptoms':payload.symptoms,'impact':payload.impact,'attempted_actions':payload.attempted_actions,'occurred_at':datetime.now(timezone.utc).isoformat()}
    content = f\"Incident {iid}. Service: {payload.service}. Title: {payload.title}. Severity: {payload.severity}. Symptoms: {payload.symptoms}. Impact: {payload.impact}. Actions attempted: {payload.attempted_actions}.\"
    memories, status = [], 'not_configured'
    try:
        memories = await recall_incidents(f'{payload.service}; {payload.symptoms}; {payload.impact}; {payload.attempted_actions}', 5)
        status = 'recall_ok'
    except Exception as exc:
        status = 'recall_error:' + type(exc).__name__
    try:
        await retain_incident(content)
        status += ';retain_ok'
    except Exception as exc:
        status += ';retain_error:' + type(exc).__name__
    recommendation, model_status = generate_recommendation(incident, memories)
    _recent.append({**incident, 'memory_status':status})
    return IncidentOut(incident_id=iid,title=payload.title,service=payload.service,severity=payload.severity,retrieved_memories=memories,recommendation=recommendation,memory_status=status,model_status=model_status)
