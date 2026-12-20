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

## Python setup
Use Python 3.10+:
```bash
cd python-backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env`, set your Hindsight and Groq credentials, then run:
```bash
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

## Java setup
Use JDK 17 and Maven:
```bash
cd java-dashboard
mvn spring-boot:run
```
Open http://localhost:8080. The Java dashboard calls the Python API on port 8000.

## Demo
1. Submit an incident about database connection-pool exhaustion.
2. The service recalls relevant prior incidents before retaining the current incident.
3. Submit a related incident and inspect the recalled memory and generated investigation brief.
4. Demonstrate that prior failed or temporary actions are not blindly repeated.

## API
- `GET /health`
- `GET /incidents` (in-process recent list for dashboard/demo)
- `POST /incidents/analyze`

## Important verification
This is a starter prototype. The Hindsight SDK API evolves; verify the adapter in `python-backend/app/memory.py` against your installed `hindsight-client` and Hindsight Cloud account. Do not claim real retention/recall until you see successful API responses. Verify Groq, Java-to-Python calls, and error paths before recording. Recommendations are decision support only; humans must validate actions. Do not connect to production or share real secrets/logs.

## Team contributions
Update this table with the actual contributors and work performed.
| Contributor | Actual work |
|---|---|
| Java contributor | Dashboard, incident intake, UI, API client |
| Python contributor | FastAPI, Hindsight memory, LLM integration |

Choose and add a license before distributing.
