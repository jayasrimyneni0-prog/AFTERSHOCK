# AFTERSHOCK — 2–3 Minute Demo Script

## Before recording
- Start the Python API and Java dashboard in separate terminals.
- Check http://localhost:8000/health and http://localhost:8080.
- Use synthetic incident information only.
- Confirm the Hindsight memory bank is `aftershock-demo`.
- Do not record API keys, terminal secrets, or private dashboard details.

## 0:00–0:25 — Introduce the problem
"Engineering teams often investigate the same production symptoms more than once. The details of earlier incidents, temporary fixes, and failed attempts can be scattered across tickets and conversations. AFTERSHOCK is a decision-support prototype that uses persistent Hindsight memory to bring that prior knowledge into a new incident."

## 0:25–0:55 — Submit the first incident
Enter:
- Title: Database connection pool exhausted
- Service: payments-api
- Severity: high
- Symptoms: Requests time out while waiting for database connections after a deployment.
- Impact: Payment requests are delayed and checkout is affected.
- Attempted actions: Restarted the application; service recovered temporarily.

Explain that the service attempts recall first, then retains the current incident in Hindsight. Point to the memory status returned by the API. Do not claim success unless the status shows it.

## 0:55–1:45 — Submit a related incident
Submit a second incident for the same service:
- Title: Repeated database connection timeouts
- Service: payments-api
- Severity: critical
- Symptoms: Connection pool is exhausted again; payment requests are failing.
- Impact: Checkout failures are increasing.
- Attempted actions: A restart was attempted previously and only helped temporarily.

Show any retrieved Hindsight memories. Explain how the LLM receives the current incident together with those recalled memories. Point out whether it warns against blindly repeating the temporary restart and suggests diagnostic checks.

## 1:45–2:20 — Explain why memory matters
"Without memory, an assistant sees only the current error report. With Hindsight, it can retrieve prior incident knowledge and use it as context. The retained incident becomes useful evidence for future investigations. The operator still validates every recommendation."

## 2:20–2:40 — Close
"AFTERSHOCK demonstrates how persistent agent memory can help teams reuse operational knowledge across incidents. This prototype is not connected to production systems and does not execute remediation."

## Evidence to capture
- Java dashboard with submitted incident.
- API response showing `recall_ok` and `retain_ok`.
- A real recalled memory from the first test when the second incident is submitted.
- The generated diagnostic brief.

If memory is empty or the API reports an error, fix the Hindsight bank ID, base URL, API key, and SDK connection before claiming the memory demonstration succeeded.
