from pydantic import BaseModel, Field

class IncidentIn(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    service: str = Field(min_length=2, max_length=100)
    severity: str = Field(default='medium', pattern='^(low|medium|high|critical)$')
    symptoms: str = Field(min_length=5, max_length=4000)
    impact: str = Field(default='', max_length=2000)
    attempted_actions: str = Field(default='', max_length=3000)
    incident_id: str | None = Field(default=None, max_length=100)

class IncidentOut(BaseModel):
    incident_id: str
    title: str
    service: str
    severity: str
    retrieved_memories: list[str]
    recommendation: str
    memory_status: str
    model_status: str
