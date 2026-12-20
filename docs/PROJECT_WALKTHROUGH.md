# Project Walkthrough — Understand the Code

This guide explains the source in the order a request travels through the application.

## 1. Big picture

The operator uses the Java web page. Java sends the form to Python. Python validates the incident, asks Hindsight for relevant earlier memories, stores the new incident, asks Groq for a draft investigation brief, and returns everything to Java.

## 2. Start with the data model

File: `python-backend/app/models.py`

- `IncidentIn` describes the fields accepted from the Java form.
- Pydantic checks required fields, string lengths, and allowed severity values.
- `IncidentOut` describes the response sent back to Java.

Why it matters: validating the request early prevents malformed incidents from being passed to memory or the LLM.

## 3. Understand the API orchestration

File: `python-backend/app/main.py`

### `GET /health`
Returns a simple process health response and whether the environment contains the Hindsight and Groq keys. This checks key presence only; it does not prove remote authentication.

### `GET /incidents`
Returns recent incident entries held in a Python list. This list is temporary and is not the Hindsight memory system.

### `POST /incidents/analyze`
This is the main workflow:

1. Accept and validate the incident.
2. Generate an incident ID if one was not supplied.
3. Build a readable incident description.
4. Call `recall_incidents()` to search Hindsight for earlier related knowledge.
5. Call `retain_incident()` to store the current report.
6. Call `generate_recommendation()` with the current report and any retrieved memories.
7. Return the retrieved memories, recommendation, and status fields.

Recall is performed before retain, so the current report is not returned as its own history.

## 4. Understand the Hindsight adapter

File: `python-backend/app/memory.py`

- `get_client()` creates one reusable Hindsight client from environment variables.
- `bank_id()` reads the configured memory bank ID.
- `retain_incident()` stores the incident using the SDK's `retain` method.
- `recall_incidents()` searches the same bank using the SDK's `recall` method.

The installed Hindsight Python client exposes synchronous convenience methods in its quick start. The adapter calls them using `asyncio.to_thread()` so the async FastAPI event loop is not blocked by the network request.

The memory bank must exist in Hindsight Cloud and its ID must match `HINDSIGHT_BANK_ID`. Check the official SDK documentation if the SDK changes.

## 5. Understand the AI prompt

File: `python-backend/app/agent.py`

The agent receives two inputs:
- The structured current incident.
- Text memories returned by Hindsight.

The prompt tells the model to:
- Distinguish facts from hypotheses.
- Avoid inventing a root cause.
- Highlight previous failed or temporary workarounds.
- Suggest diagnostic checks instead of automatic remediation.
- State clearly when no relevant memory was retrieved.

The LLM is not the memory store. Hindsight supplies the remembered information; Groq drafts the response using that information.

## 6. Understand the Java dashboard

### Application entry point
File: `java-dashboard/src/main/java/com/aftershock/dashboard/DashboardApplication.java`

Starts Spring Boot.

### Controller
File: `IncidentController.java`

- `GET /` displays the form and checks whether Python responds.
- `POST /analyze` receives browser fields, builds a JSON-compatible map, and calls the Python client.
- If the Python API is unavailable, it adds an error message to the page.

### REST client
File: `IncidentClient.java`

Uses Spring's `RestClient` to:
- Send the incident as JSON to `/incidents/analyze`.
- Call `/health` to check if the API is reachable.

### Response model
File: `IncidentView.java`

A Java record matching the JSON response from Pydantic.

### HTML page
File: `src/main/resources/templates/index.html`

Displays:
- Incident input fields.
- API status indicator.
- Returned incident ID and severity.
- Hindsight memories.
- Generated investigation brief.

## 7. One request, from click to response

```text
Browser
  |
  | Submit incident form
  v
IncidentController.java
  |
  v
IncidentClient.java
  |
  | POST /incidents/analyze (JSON)
  v
python-backend/app/main.py
  |
  +----> memory.py: recall previous incidents
  |
  +----> memory.py: retain current incident
  |
  +----> agent.py: ask Groq to draft a brief
  |
  v
Pydantic response model
  |
  v
Java IncidentView
  |
  v
Thymeleaf displays memories and recommendation
```

## 8. What to explain to a judge

- Java is the operator interface; it does not implement memory.
- FastAPI is the integration layer.
- Hindsight is the persistent memory service.
- Groq generates the natural-language investigation brief using retrieved memory.
- The application is decision support only; it does not execute production commands.
