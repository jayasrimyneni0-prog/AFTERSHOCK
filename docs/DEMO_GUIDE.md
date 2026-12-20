# AFTERSHOCK Demo Guide

## Goal of the demo

Show a clear before/after story: an assistant with no past context has limited knowledge; an assistant using Hindsight can retrieve an earlier incident and use it as additional evidence during a later investigation.

The demo must show **real** Hindsight results. Do not type fake memories into the UI or claim memory succeeded when the API status shows an error.

## Pre-demo checklist

- [ ] Hindsight Cloud is reachable.
- [ ] Memory bank `aftershock-demo` exists.
- [ ] Python `.env` contains the real Hindsight API key and Groq API key.
- [ ] Python dependencies are installed.
- [ ] Python API runs on port 8000.
- [ ] Java dashboard runs on port 8080.
- [ ] `GET /health` is reachable.
- [ ] The second incident response contains the first incident in `retrieved_memories`.
- [ ] The screen recording does not expose API keys or private data.

## Two-interaction scenario

Use only synthetic data.

### Interaction 1 — record an earlier event

- Title: Database connection pool exhausted
- Service: payments-api
- Severity: high
- Symptoms: Requests intermittently time out while waiting for database connections after a deployment.
- Impact: Payment requests are delayed and checkout is affected.
- Attempted actions: Restarting the application restored service temporarily.

Submit the incident. Confirm the response's memory status contains a successful retain indicator (for example, `retain_ok`). This is the record that a later request should be able to recall.

### Interaction 2 — submit a related event

- Title: Repeated database connection timeouts
- Service: payments-api
- Severity: critical
- Symptoms: The connection pool is exhausted again and payment requests are failing.
- Impact: Checkout failures are increasing.
- Attempted actions: The previous restart only helped temporarily.

Submit this second incident. Inspect `retrieved_memories`. Confirm the earlier incident is actually present. Explain that the LLM receives this recalled information with the current event and should avoid blindly recommending the same temporary action without new evidence.

## Suggested 2-minute narration

"Production incidents are not always new. Teams can lose time when earlier investigations and failed workarounds are scattered across tickets and conversations.

AFTERSHOCK is a decision-support prototype that gives an incident assistant persistent memory. Here is our first synthetic incident: database connection-pool exhaustion in payments-api. We retain the report in Hindsight.

Now we submit a related incident. Before storing this new report, the service recalls relevant prior memories from the Hindsight bank. You can see the earlier incident here. The AI receives both the current report and the recalled context, so it can point out that the previous restart was only temporary and suggest further diagnostic checks.

Hindsight is the persistent memory layer. The language model drafts the investigation brief, while an engineer remains responsible for validating all actions. This prototype does not connect to production systems or execute remediation."

## Evidence to capture

1. First response with successful Hindsight retention status.
2. Second response with the first incident visible in recalled memories.
3. Generated brief referring to the previous temporary action.
4. Dashboard and API docs page without any visible credentials.

## If the demo fails

- If Hindsight says bank not found, create the configured bank in Hindsight Cloud or align `HINDSIGHT_BANK_ID` with the bank ID you created.
- If authentication fails, check the API key and base URL.
- If memory status reports recall or retain errors, do not present the demo as a successful memory demonstration.
- If no memory is recalled, verify you used the same bank ID for both incidents and try a more specific query.
- If Groq is not configured, the API can still show memory status, but the generated recommendation will not be available.
- If Java cannot connect, confirm FastAPI is running at `http://localhost:8000`.
