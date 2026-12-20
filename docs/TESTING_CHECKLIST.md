# Testing and Final Verification Checklist

Use this document before recording or submitting. Mark an item complete only after you personally observe it working.

## A. Local prerequisites

- [ ] JDK 17 installed (`java -version`).
- [ ] Maven installed (`mvn -version`).
- [ ] Python 3.10+ installed (`python --version`).
- [ ] Python virtual environment created and activated.
- [ ] Python packages installed from `requirements.txt`.
- [ ] Hindsight Cloud API key configured locally.
- [ ] Hindsight memory bank exists and its ID matches the local .env value.
- [ ] Groq model is set to openai/gpt-oss-120b or another currently supported model.
- [ ] Groq API key configured locally.
- [ ] .env is not tracked by Git.

## B. Python backend

From the `python-backend` directory:

```bash
python -m compileall -q app
pytest -q
uvicorn app.main:app --reload --port 8000
```

- [ ] Compile command completes.
- [ ] Unit and API-flow tests pass.
- [ ] `http://localhost:8000/health` responds.
- [ ] `http://localhost:8000/docs` opens.
- [ ] Health response shows required key values are present.

Remember: key presence is not proof that remote authentication works.

## C. Real Hindsight test

1. Submit the first incident with a unique synthetic phrase, such as `AFTERSHOCK DEMO CASE 741: payments database pool saturation`.
2. Check the response's `memory_status` includes successful retain status.
3. Submit a second incident using the same service and the phrase `AFTERSHOCK DEMO CASE 741` in the symptoms or incident text.
4. Check the response's `memory_status` includes successful recall status.
5. Confirm `retrieved_memories` actually contains the first incident text.

- [ ] First incident retained successfully.
- [ ] Second incident recalled successfully.
- [ ] First incident text appears in the second response's retrieved memories.

If step 5 fails, do not claim the demo proves memory reuse. Check bank ID, key, base URL, and query relevance.

## D. Groq test

- [ ] A valid Groq key is present.
- [ ] `model_status` indicates successful generation.
- [ ] The recommendation identifies retrieved evidence where relevant.
- [ ] The recommendation does not claim an unverified root cause.
- [ ] The recommendation does not instruct the system to perform automatic remediation.

## E. Java dashboard

From the `java-dashboard` directory:

```bash
mvn spring-boot:run
```

- [ ] Maven build completes.
- [ ] `http://localhost:8080` opens.
- [ ] Dashboard shows the Python API as reachable.
- [ ] Submitting the form reaches FastAPI.
- [ ] The dashboard displays returned memory and recommendation.
- [ ] The investigation brief is readable and the memory/model statuses are visible.
- [ ] If Python is stopped, the dashboard shows an understandable error.

## F. Submission evidence

- [ ] GitHub repository is public.
- [ ] README describes architecture, installation, and limitations.
- [ ] Both contributors' actual work is listed accurately.
- [ ] Screenshots are from the real running application.
- [ ] Demo recording shows real retain and recall responses.
- [ ] Band AI Desktop requirement from the event problem statement has been completed by the participating members.
- [ ] No API keys, passwords, confidential logs, or personal data appear in screenshots or recording.
- [ ] Team video is uploaded publicly as required by the event guide.
- [ ] Each contributor completes their own article and social post as required by the event guide.

## Do not mark these as complete based on source code alone

A code file containing a Hindsight call does not prove the call succeeded. A green Python unit test does not prove Hindsight Cloud is reachable. A dashboard loading does not prove Java-to-Python integration works. Capture the actual test output.
