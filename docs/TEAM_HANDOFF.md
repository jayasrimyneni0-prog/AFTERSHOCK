# Team Handoff and Work Split

This project is split by language so both members can work in parallel.

## Member A — Java dashboard

Owns `java-dashboard/`.

Responsibilities:
1. Run the Spring Boot dashboard.
2. Understand the incident form and fields.
3. Maintain the Java-to-Python REST client.
4. Improve the operator-facing UI and result display.
5. Test the dashboard against the live Python API.
6. Capture screenshots of the working application.

Key files:
- `DashboardApplication.java` — Spring Boot entry point.
- `IncidentController.java` — handles browser form submissions.
- `IncidentClient.java` — sends HTTP requests to FastAPI.
- `IncidentView.java` — maps JSON response data into a Java record.
- `templates/index.html` — dashboard page.
- `application.properties` — local server and Python API configuration.

## Member B — Python, AI, and Hindsight

Owns `python-backend/`.

Responsibilities:
1. Create or verify the Hindsight memory bank `aftershock-demo`.
2. Configure Hindsight and Groq credentials locally.
3. Run the FastAPI service.
4. Verify that an incident is retained successfully.
5. Verify that a later related incident recalls the earlier one.
6. Check the quality and safety of the generated investigation brief.
7. Explain the Hindsight integration to judges.

Key files:
- `app/main.py` — API routes and request orchestration.
- `app/models.py` — input and output validation.
- `app/memory.py` — Hindsight client and retain/recall operations.
- `app/agent.py` — Groq prompt and response generation.
- `tests/test_models.py` — basic request validation test.
- `.env.example` — names of required local configuration variables.

## Shared responsibilities

Both members should:
- Understand the complete request flow from browser to Hindsight and back.
- Run the same two-incident demo.
- Verify that the second incident actually retrieves the first incident from Hindsight.
- Review README and demo script for accuracy.
- Describe their actual contributions honestly in the final submission.

## API contract — agree before changing code

### POST `/incidents/analyze`

Request:
```json
{
  "title": "Database pool exhausted",
  "service": "payments-api",
  "severity": "high",
  "symptoms": "Requests time out while waiting for database connections",
  "impact": "Payment requests are delayed",
  "attempted_actions": "Application restart helped only temporarily"
}
```

Response shape:
```json
{
  "incident_id": "INC-EXAMPLE",
  "title": "Database pool exhausted",
  "service": "payments-api",
  "severity": "high",
  "retrieved_memories": [],
  "recommendation": "Human-reviewed diagnostic brief...",
  "memory_status": "recall_ok;retain_ok",
  "model_status": "configured"
}
```

The sample response is illustrative. Real IDs, memories, statuses, and recommendations depend on the live services and credentials.

## Do not commit secrets

Each member should keep their own local `.env`. Never send API keys in chat, screenshots, GitHub issues, commits, or the demo recording. The repository's `.gitignore` excludes `.env`.
