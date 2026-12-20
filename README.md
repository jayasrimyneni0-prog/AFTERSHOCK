# AFTERSHOCK
## Incident Memory & Response Agent

**Tagline:** Learn from yesterday's incidents before investigating today's outage.

AFTERSHOCK is a human-in-the-loop incident-response prototype for engineering teams. It records structured incident reports, retrieves relevant past incident knowledge from **Hindsight**, and gives an operator a cautious investigation brief using a language model.

The core idea is simple: engineering teams should not have to rediscover the same operational lesson every time a similar failure returns. When a new incident arrives, AFTERSHOCK searches the team's earlier incident memory for related symptoms, services, impact, and attempted fixes. It supplies that retrieved context to the AI so the response can take the team's history into account.

> **Important:** This is a prototype for a controlled demo. It is not connected to production infrastructure, does not read real logs or metrics, and never executes remediation. All suggestions require human review. Use synthetic incidents only.

---

## Contents

- [Problem and solution](#problem-and-solution)
- [What makes memory central](#what-makes-memory-central)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Team responsibilities](#team-responsibilities)
- [Prerequisites](#prerequisites)
- [Hindsight Cloud setup](#hindsight-cloud-setup)
- [Run the Python backend](#run-the-python-backend)
- [Run the Java dashboard](#run-the-java-dashboard)
- [End-to-end demo](#end-to-end-demo)
- [API reference](#api-reference)
- [Testing and verification](#testing-and-verification)
- [Troubleshooting](#troubleshooting)
- [Known limitations](#known-limitations)
- [Project documents](#project-documents)

---

## Problem and solution

### The problem

When a production issue happens, engineers investigate it, try mitigations, record observations, and eventually resolve it. Later, a similar symptom can return. The earlier knowledge may be scattered across tickets, chat messages, incident notes, or individual memory.

A generic one-shot chatbot only sees the current question. It may recommend an action that was already attempted or overlook that a previous workaround helped only temporarily.

### The solution

AFTERSHOCK gives incident reports a persistent memory layer. It aims to:

1. Store structured incident information in Hindsight.
2. Recall potentially relevant earlier incidents when a new report is submitted.
3. show which historical memories were retrieved.
4. Pass the current incident and recalled context to Groq.
5. Draft a cautious investigation brief that distinguishes known information from hypotheses and flags previous temporary or unsuccessful actions.

### Example use case

A team reports database connection-pool exhaustion in `payments-api`. Restarting the application temporarily restores service. A later incident reports similar connection timeouts.

Without memory, an assistant may suggest restarting the application again. With relevant Hindsight memory, AFTERSHOCK can tell the operator that the same temporary action was previously attempted and recommend investigating the recurring connection issue instead of blindly repeating the workaround.

This is an illustrative scenario, not a claim that the application has diagnosed a real production outage.

---

## What makes memory central

Hindsight is not just a chat-history panel. It is the persistent knowledge layer used by the application.

| Stage | What happens | Why it matters |
|---|---|---|
| First incident | AFTERSHOCK calls Hindsight `retain` | The incident becomes available as future memory |
| Later incident | AFTERSHOCK calls Hindsight `recall` before retaining the new report | Earlier incident evidence can be retrieved |
| AI analysis | Current incident and recalled memories are sent to Groq | The response can use past context |
| Next incident | The new report is retained too | The memory base can grow over repeated interactions |

**Important implementation detail:** the backend recalls before retaining the current report. This prevents the current report from appearing as its own prior incident.

The Python `/incidents` endpoint keeps a small in-process list for recent dashboard activity. That list is not persistent memory. Hindsight is the memory store.

---

## Architecture

```mermaid
flowchart TD
    OP[Engineer / Operator] --> UI[Java Spring Boot Dashboard]
    UI -->|HTTP POST /incidents/analyze| API[Python FastAPI]
    API -->|Recall prior incident context| H[(Hindsight Memory Bank)]
    API -->|Retain current incident| H
    API -->|Current incident + recalled context| LLM[Groq LLM]
    LLM --> API
    API -->|Memory status + investigation brief| UI
    UI --> OP
```

### Responsibilities by component

**Java dashboard**
- Collects incident title, affected service, severity, symptoms, business impact, and attempted actions.
- Sends the form data to the Python API.
- Displays the incident ID, recalled memories, memory status, and investigation brief.
- Does not call Hindsight directly.

**Python API**
- Validates incoming data.
- Orchestrates recall, retain, and AI generation.
- Returns explicit status values so connection failures are visible.
- Exposes an interactive API reference at `/docs`.

**Hindsight**
- Stores incident information in the configured memory bank.
- Retrieves context relevant to a later incident.
- Makes knowledge available across separate API requests and application restarts, subject to the configured bank and service.

**Groq**
- Generates the investigation brief using the current report and retrieved memory.
- Does not independently prove a root cause.
- Can be replaced without changing the Hindsight memory adapter.

---

## Event-specific participant requirement

The HackWith Hyderabad 4.0 problem statement separately asks participants to download and use Band AI Desktop. Band AI Desktop is not a runtime dependency of AFTERSHOCK and is not part of the Java/Python application architecture; complete that organizer requirement separately.

---

## Technology stack

| Technology | Used for |
|---|---|
| Java 17 | Dashboard application |
| Spring Boot | Web server and Java controller |
| Thymeleaf | Dashboard HTML rendering |
| Python 3.10+ | AI and memory service |
| FastAPI | REST API |
| Pydantic | Request/response validation |
| Hindsight Cloud | Persistent agent memory |
| `hindsight-client` | Python SDK for Hindsight |
| Groq | Language-model response generation |
| GitHub | Source control and project documentation |

---

## Repository structure

```text
AFTERSHOCK/
├── .github/
│   └── workflows/
│       └── python-tests.yml
├── docs/
│   ├── API_REFERENCE.md
│   ├── ARCHITECTURE.md
│   ├── DEMO_GUIDE.md
│   └── TEAM_HANDOFF.md
├── python-backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   ├── main.py
│   │   ├── memory.py
│   │   └── models.py
│   ├── tests/
│   │   └── test_models.py
│   ├── .env.example
│   └── requirements.txt
├── java-dashboard/
│   ├── src/main/
│   │   ├── java/com/aftershock/dashboard/
│   │   │   ├── DashboardApplication.java
│   │   │   ├── IncidentClient.java
│   │   │   ├── IncidentController.java
│   │   │   └── IncidentView.java
│   │   └── resources/
│   │       ├── application.properties
│   │       └── templates/index.html
│   └── pom.xml
├── .gitignore
├── DEMO_SCRIPT.md
└── README.md
```

### What each source file does

| File | Explanation |
|---|---|
| `python-backend/app/main.py` | FastAPI endpoints and orchestration of recall → retain → AI response |
| `python-backend/app/memory.py` | Creates the Hindsight client and implements persistent retain/recall |
| `python-backend/app/agent.py` | Builds the cautious prompt and calls Groq |
| `python-backend/app/models.py` | Defines validated incident input and response models |
| `python-backend/tests/test_models.py` | Basic test for incident input validation |
| `java-dashboard/.../DashboardApplication.java` | Starts Spring Boot |
| `java-dashboard/.../IncidentController.java` | Receives browser form submissions and calls the client |
| `java-dashboard/.../IncidentClient.java` | Sends JSON to the Python API |
| `java-dashboard/.../IncidentView.java` | Maps the Python response to a Java record |
| `templates/index.html` | Displays the incident form and result |
| `application.properties` | Defines the dashboard port and Python API base URL |

---

## Team responsibilities

## Project components and contribution areas

The repository has two main application components. Contributors may work across both components; the following map explains where each responsibility lives.

### Java dashboard — `java-dashboard/`

- Spring Boot entry point and web server.
- Incident form and Thymeleaf user interface.
- Java HTTP client that sends JSON to FastAPI over HTTP/1.1.
- Displays the incident ID, recalled memories, memory status, model status, and investigation brief.

### Python memory and AI service — `python-backend/`

- FastAPI request validation and orchestration.
- Hindsight Cloud adapter for persistent `retain` and `recall`.
- Groq integration for evidence-led investigation briefs.
- Unit and API-flow tests that mock external services.

### End-to-end responsibility

Anyone presenting the project should be able to explain the full flow: the dashboard sends a structured incident to FastAPI; FastAPI recalls relevant prior memories from Hindsight, retains the current incident, and passes the incident plus recalled context to Groq. The resulting brief is returned to the dashboard for human review.

For the file-by-file guide and API contract, see [docs/TEAM_HANDOFF.md](docs/TEAM_HANDOFF.md).

---

## Prerequisites

Install these before running the project:

- JDK 17.
- Apache Maven 3.8+.
- Python 3.10 or newer.
- Git.
- A Hindsight Cloud account and API key.
- A Groq account and API key.
- VS Code or another editor.

This project uses two local servers:
- Python API: `http://localhost:8000`
- Java dashboard: `http://localhost:8080`

---

## Hindsight Cloud setup

1. Open [Hindsight Cloud](https://ui.hindsight.vectorize.io).
2. Create or open your Hindsight Cloud account.
3. Create a memory bank with the exact ID `aftershock-demo`.
4. Copy the API key from the dashboard.
5. Use the Cloud API base URL `https://api.hindsight.ai`.

The Python client documentation describes the `Hindsight` client and its `retain` and `recall` operations:
- [Official Python client quick start](https://hindsight.ai/oss/sdks/python)
- [Hindsight Python SDK guide](https://docs.hindsight.ai/cloud/python-sdk/)

If your deployment provides a different API URL, use the URL shown in that deployment's connection instructions and update `HINDSIGHT_API_URL`.

---

## Run the Python backend

Open a terminal in the repository and run:

```bash
cd python-backend
python -m venv .venv
```

Install dependencies using the virtual environment's Python executable.

**Windows PowerShell or Command Prompt** (does not require script activation):

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux**

```bash
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create a local file named `.env` by copying `.env.example`. Fill it with your own keys:

```env
HINDSIGHT_API_URL=https://api.hindsight.ai
HINDSIGHT_API_KEY=your_hindsight_key
HINDSIGHT_BANK_ID=aftershock-demo
GROQ_API_KEY=your_groq_key
GROQ_MODEL=openai/gpt-oss-120b
```

Do not commit this file. The repository ignores `.env`.

Start the API.

**Windows PowerShell or Command Prompt:**

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

**macOS / Linux (with the virtual environment activated):**

```bash
uvicorn app.main:app --reload --port 8000
```

Open:
- API health: http://localhost:8000/health
- Interactive API documentation: http://localhost:8000/docs

Keep this terminal open while using the Java dashboard.

---

## Run the Java dashboard

Open a second terminal:

```bash
cd java-dashboard
mvn spring-boot:run
```

Open the dashboard:

http://localhost:8080

The dashboard submits the form to Java, and Java forwards the request to the Python API at `http://localhost:8000`.

If the Python service is hosted somewhere else, update `aftershock.api-url` in `java-dashboard/src/main/resources/application.properties`.

---

## End-to-end demo

Use synthetic information only. The objective is to prove actual memory retrieval, not simply to show a polished interface.

### Interaction 1 — retain an earlier incident

Submit:

| Field | Value |
|---|---|
| Title | Database connection pool exhausted |
| Service | payments-api |
| Severity | high |
| Symptoms | Requests intermittently time out while waiting for database connections after a deployment. |
| Impact | Payment requests are delayed and checkout is affected. |
| Attempted actions | Restarting the application restored service temporarily. |

After submission, inspect the returned `memory_status`. Confirm the retain operation succeeded.

### Interaction 2 — recall the earlier incident

Submit a related event:

| Field | Value |
|---|---|
| Title | Repeated database connection timeouts |
| Service | payments-api |
| Severity | critical |
| Symptoms | The connection pool is exhausted again and payment requests are failing. |
| Impact | Checkout failures are increasing. |
| Attempted actions | The previous restart only helped temporarily. |

Inspect `retrieved_memories`. Confirm the first incident is actually present. Then inspect the AI brief and explain how the earlier temporary action influences the investigation suggestions.

### What to say to judges

"AFTERSHOCK is an incident-response assistant built around persistent memory. We first record an incident and retain it in Hindsight. When a related incident occurs later, the backend recalls relevant historical context before storing the new report. The AI then receives the current incident and that retrieved memory together. This allows the investigation brief to refer to earlier observations and avoid blindly repeating a temporary workaround. The tool supports engineers; it does not execute production changes."

Full narration and checklist: [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md) and [DEMO_SCRIPT.md](DEMO_SCRIPT.md).

---

## API reference

Base URL: `http://localhost:8000`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Shows API status and whether credentials are present |
| GET | `/incidents` | Shows recent process-local demo records |
| POST | `/incidents/analyze` | Recalls prior memory, retains the current incident, and generates a brief |

Example request to `POST /incidents/analyze`:

```json
{
  "title": "Repeated connection timeouts",
  "service": "payments-api",
  "severity": "critical",
  "symptoms": "Requests time out while waiting for database connections",
  "impact": "Checkout is degraded",
  "attempted_actions": "Restart helped temporarily during the previous incident"
}
```

Full request and response explanation: [docs/API_REFERENCE.md](docs/API_REFERENCE.md).

**Note:** `/health` confirms that credential values are present in the local environment. It does not authenticate against Hindsight or Groq. Confirm real operations using the analysis endpoint and its returned status values.

---

## Testing and verification

Before presenting the project, verify each of these checks on the machine used for the demo:

- [ ] Python dependencies install successfully.
- [ ] Python source compiles.
- [ ] Unit tests pass.
- [ ] FastAPI starts and `/health` responds.
- [ ] Hindsight memory bank exists and the API key works.
- [ ] First incident returns a successful retain status.
- [ ] Second incident returns a successful recall status.
- [ ] The first incident appears in the second response's retrieved memories.
- [ ] Groq generates a brief, or its missing/error status is clearly shown.
- [ ] Java dashboard starts.
- [ ] Java can submit an incident to Python.
- [ ] No API key appears in GitHub, browser screenshots, or video.

Example quick checks from `python-backend/`:

```bash
python -m compileall -q app
pytest -q
```

GitHub Actions runs Python compilation, Python API-flow tests, and a Java 17 Maven package build on pushes and pull requests. A green CI check does not prove remote Hindsight or Groq credentials work; the live two-incident demonstration verifies those integrations.

---

## Troubleshooting

| Problem | What to check |
|---|---|
| `ModuleNotFoundError` | Activate the Python virtual environment and run `pip install -r requirements.txt` |
| Hindsight bank not found | Create the bank or make `HINDSIGHT_BANK_ID` match the existing bank ID |
| Hindsight authentication error | Check API key and API base URL |
| Hindsight recall returns no memories | Use the same bank ID for both incidents; submit the second incident after the first retain succeeds |
| Groq is not configured | Add a valid `GROQ_API_KEY` to the local `.env` |
| Java says Python API is offline | Start FastAPI on port 8000 and check `/health` |
| Maven command not found | Install Maven and confirm `mvn -version` works |
| Port already in use | Stop the other process or change the configured application port |

---

## Known limitations

- This is a starter prototype, not a production incident-management platform.
- Recent incident display data is held in Python process memory and resets when the API restarts. Hindsight stores persistent memory.
- The sample scenario is synthetic.
- No production telemetry, log ingestion, alerting, authentication, multi-tenant authorization, or automated remediation is implemented.
- Similar symptoms do not prove identical root causes.
- Model output can be wrong or incomplete. Engineers must validate all recommendations.
- Do not use confidential production incidents or connect this prototype to live infrastructure.

---

## Project documents

- [Architecture and data flow](docs/ARCHITECTURE.md)
- [Team responsibilities and handoff](docs/TEAM_HANDOFF.md)
- [Demo guide and troubleshooting](docs/DEMO_GUIDE.md)
- [API reference](docs/API_REFERENCE.md)
- [Video narration script](DEMO_SCRIPT.md)

## Team contributions

List every registered team member using the exact names from event registration. Describe only work that each person actually completed; do not infer contributions from the component map above.

| Team member (registered full name) | Actual contribution |
|---|---|
| Add registered member | Describe work genuinely completed |
| Add registered member | Describe work genuinely completed |

## License

No license has been selected yet. Add an appropriate license before allowing others to reuse or distribute this project.
