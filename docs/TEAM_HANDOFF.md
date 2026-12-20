# Component Guide and API Handoff

This document explains the two application components and the contract between them. It is a component map, not a required division of work.

## Java dashboard — \`java-dashboard/\`

Responsibilities:
1. Start the Spring Boot application on port 8080.
2. Collect title, service, severity, symptoms, business impact, and attempted actions.
3. Serialize the incident as JSON and send it to the Python API over HTTP/1.1.
4. Display the incident ID, retrieved memories, memory status, model status, and investigation brief.
5. Show a useful error if the Python API cannot process the request.

Key files:
- \`DashboardApplication.java\` — Spring Boot entry point.
- \`IncidentController.java\` — handles browser form submissions.
- \`IncidentClient.java\` — sends the JSON request to FastAPI.
- \`IncidentView.java\` — maps the API response into a Java record.
- \`templates/index.html\` — dashboard page.
- \`application.properties\` — dashboard port and Python API base URL.

## Python memory and AI service — \`python-backend/\`

Responsibilities:
1. Validate incoming incident reports with Pydantic.
2. Recall relevant prior incidents from the configured Hindsight bank.
3. Retain the new incident in Hindsight after recall.
4. Pass the current incident and retrieved memories to Groq.
5. Return memory/model status explicitly with the investigation brief.

Key files:
- \`app/main.py\` — API routes and request orchestration.
- \`app/models.py\` — input and output validation.
- \`app/memory.py\` — Hindsight client and retain/recall operations.
- \`app/agent.py\` — Groq prompt, response generation, and output normalization.
- \`tests/test_models.py\` — model validation and API orchestration tests.
- \`.env.example\` — required local configuration variable names.

## End-to-end request flow

1. An operator submits an incident in the Java dashboard.
2. Java sends a JSON POST to \`http://localhost:8000/incidents/analyze\`.
3. FastAPI validates the request.
4. The backend calls Hindsight recall before retain so the current incident is not retrieved as its own history.
5. The backend stores the current incident in Hindsight.
6. Groq receives the current incident and retrieved memories and drafts a cautious investigation brief.
7. FastAPI returns the incident ID, memories, memory status, model status, and brief.
8. Java displays the response for human review.

## API contract — POST \`/incidents/analyze\`

Request:
\`\`\`json
{
  "title": "Database pool exhausted",
  "service": "payments-api",
  "severity": "high",
  "symptoms": "Requests time out while waiting for database connections",
  "impact": "Payment requests are delayed",
  "attempted_actions": "Application restart helped only temporarily"
}
\`\`\`

Response shape:
\`\`\`json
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
\`\`\`

The response is illustrative. Real IDs, memories, statuses, and recommendations depend on the live services and configured credentials.

## Run both components

Python API (from \`python-backend/\`):

**Windows PowerShell or Command Prompt**
\`\`\`powershell
.\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --reload --port 8000
\`\`\`

**macOS / Linux (after activating the virtual environment)**
\`\`\`bash
uvicorn app.main:app --reload --port 8000
\`\`\`

Java dashboard (from \`java-dashboard/\`):
\`\`\`bash
mvn spring-boot:run
\`\`\`

Open \`http://localhost:8080\`. Keep both terminal processes running.

## Safety and secret handling

- Keep API keys only in the local \`python-backend/.env\` file.
- Never commit \`.env\`, paste keys into issues, or show keys in recordings.
- Use synthetic incidents in the demo.
- The application does not connect to production telemetry or execute remediation.
- An engineer must validate every suggested diagnostic action.
