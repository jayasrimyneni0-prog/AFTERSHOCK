# AFTERSHOCK Architecture

## 1. What the system is

AFTERSHOCK is a human-in-the-loop incident-response assistant. It helps an engineer compare a new incident with incidents the team has previously recorded. The main value is continuity: a later investigation can reuse prior observations, attempted actions, and outcomes instead of starting with an empty context.

It does **not** connect to production infrastructure, execute commands, restart services, or prove a root cause. It produces decision-support notes for an engineer to review.

## 2. Component diagram

```mermaid
flowchart TD
    U[Engineer / Operator] --> J[Java Spring Boot Dashboard]
    J -->|HTTP POST /incidents/analyze| P[Python FastAPI]
    P -->|Recall prior incident context| H[(Hindsight Memory Bank)]
    P -->|Retain current incident| H
    P -->|Current incident + recalled memories| G[Groq LLM]
    G --> P
    P -->|Evidence and recommendation| J
    J --> U
```

## 3. Responsibility of each component

### Java dashboard
- Presents the incident form.
- Collects title, service, severity, symptoms, impact, and attempted actions.
- Sends JSON to the Python API.
- Displays the incident ID, memory status, recalled memories, and generated investigation brief.
- Does not call Hindsight directly.

### Python API
- Validates requests with Pydantic models.
- Builds a structured incident description.
- Asks Hindsight for relevant prior context before storing the current incident. This ordering avoids retrieving the just-submitted incident as its own "past" memory.
- Stores the new incident in the configured Hindsight bank.
- Sends the current incident and retrieved context to Groq for a cautious, human-reviewed brief.
- Returns both the memory status and model status so that failures are visible.

### Hindsight
- Stores incident knowledge persistently in a memory bank.
- Recalls context relevant to a later incident query.
- Is the core memory layer; the in-process Python list is only a recent-activity convenience for the demo UI and is not the persistence mechanism.

### Groq
- Drafts a concise investigation brief using the incident and retrieved memories.
- Must not invent a root cause or suggest unreviewed destructive remediation.
- Is replaceable independently from the memory adapter.

## 4. Incident data lifecycle

1. Operator submits an incident from the Java dashboard.
2. Java sends a JSON request to `POST /incidents/analyze`.
3. FastAPI validates the payload.
4. Python asks Hindsight to recall prior incidents related to the service, symptoms, impact, and actions tried.
5. Python retains the current incident in the memory bank.
6. Python generates a response using Groq and the recalled context.
7. FastAPI returns the result to Java.
8. Java displays the memories and recommendation for operator review.

## 5. Why recall happens before retain

The current request describes the incident being investigated now. If it is stored before recall, a memory search can return the same current incident, which weakens the demo. AFTERSHOCK therefore recalls first and retains the current report after the search. On the next related incident, the earlier report is available for retrieval.

## 6. Memory design

For this prototype, one shared bank named `aftershock-demo` is used for the team's synthetic demo incidents. For a real multi-team or production design, memory access would need tenant isolation, access controls, retention policies, audit trails, and a deliberate strategy for separating services or organizations. Do not put real production incident details into this public prototype.

## 7. Failure behavior

- Missing Hindsight credentials: memory operations report an error; do not claim memory is working.
- Missing Groq key: the API returns a safe message explaining that model generation is not configured.
- Hindsight recall returns no results: the agent should explicitly say it has no prior memory rather than inventing history.
- Python API unreachable: the Java dashboard displays an API error.
- Similar symptoms: they may indicate different root causes. The recommendation is a hypothesis/checklist, not an authoritative diagnosis.

## 8. Current prototype boundaries

- Recent incident list is held in process memory and disappears when Python restarts. Hindsight is the persistent memory layer.
- No production log ingestion, metrics integrations, alerting integrations, automated remediation, user authentication, or role-based access control are included.
- Sample incidents are synthetic.
- All recommendations require human review.
