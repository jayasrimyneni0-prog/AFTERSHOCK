# AFTERSHOCK — Incident Memory & Response Agent

AFTERSHOCK is a prototype incident-response assistant for engineering teams. It records incident reports, recalls relevant prior incidents through Hindsight, and drafts cautious diagnostic recommendations. Sample incidents are synthetic.

## Architecture
- Java 17 / Spring Boot: operator dashboard and incident intake.
- Python / FastAPI: incident analysis API.
- Hindsight: persistent incident memory using retain and recall.
- Groq: LLM-generated diagnostic brief.

## Layout
- `python-backend/`: FastAPI, Hindsight adapter, Groq agent, tests.
- `java-dashboard/`: Spring Boot + Thymeleaf dashboard.

## 1. Configure Hindsight Cloud
1. Create or open your Hindsight Cloud account at https://ui.hindsight.vectorize.io (the current Hindsight documentation is at https://docs.hindsight.ai/).
2. Create a memory bank with the ID `aftershock-demo`.
3. Copy your API key and use the Cloud API base URL `https://api.hindsight.ai`.

The Python adapter uses the official `hindsight-client` async methods `aretain` and `arecall`. See https://hindsight.ai/oss/sdks/python.

## 2. Configure and run the Python service
Use Python 3.10+:
```bash
cd python-backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# Windows cmd: .venv\\Scripts\\activate.bat
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env`. Set `HINDSIGHT_API_KEY` and `GROQ_API_KEY`. Keep `.env` private and never commit it.
```bash
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

## 3. Run the Java dashboard
Use JDK 17 and Maven:
```bash
cd java-dashboard
mvn spring-boot:run
```
Open http://localhost:8080. The Java dashboard calls the Python API on port 8000.

## Demo flow
1. Submit a database connection-pool incident with a symptom and an attempted action.
2. Submit a second, related incident.
3. Inspect the prior incident memories retrieved by Hindsight and the resulting diagnostic brief.
4. Explain how the recommendation changes when relevant previous incident evidence is available.

## API
- `GET /health`
- `GET /incidents` (in-process recent list for dashboard/demo; not persistent memory)
- `POST /incidents/analyze` (recall prior incident memory, retain current incident, and generate a brief)

## Important verification
This repository is a starter prototype, not a production incident-management system. Before submitting or recording, run it with your real credentials and verify the response reports `recall_ok` and `retain_ok` in its memory status. Verify the retrieved memory contains the earlier test incident. Also verify Groq generation and Java-to-Python communication. Do not claim persistent memory works until these checks pass.

Recommendations are decision support only; human operators must validate every action. Do not connect this prototype to production systems or use confidential production logs. Sample scenarios are synthetic. A similar symptom is not proof of an identical root cause.

## Team contributions
Replace these placeholders with the actual contributors and work performed.
| Contributor | Actual work |
|---|---|
| Java contributor | Dashboard, incident intake, UI, API client |
| Python contributor | FastAPI, Hindsight memory, LLM integration |

Choose and add a license before distributing.
