# API Reference

Base URL for local development: `http://localhost:8000`

## GET /health

Returns whether the API process is running and whether required credentials are present in its environment.

Example:
```json
{
  "status": "ok",
  "hindsight_configured": true,
  "groq_configured": true
}
```

Credential presence is not a live connectivity test. A true value does not prove the credentials are accepted by the remote service.

## POST /incidents/analyze

Accepts one new incident, recalls related prior context, retains the current incident, and returns a generated investigation brief.

### Request fields

| Field | Type | Required | Meaning |
|---|---|---:|---|
| title | string | Yes | Short incident name |
| service | string | Yes | Affected service or component |
| severity | low/medium/high/critical | No | Defaults to medium |
| symptoms | string | Yes | Observed behavior and errors |
| impact | string | No | User or business impact |
| attempted_actions | string | No | Actions already tried |
| incident_id | string | No | Optional caller-supplied ID |

### Example request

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

### Response fields

| Field | Meaning |
|---|---|
| incident_id | ID assigned to this report |
| retrieved_memories | Text returned by Hindsight recall |
| recommendation | Draft investigation brief |
| memory_status | Separate recall and retain outcome indicators |
| model_status | Groq configuration or generation status |

A response with an error in `memory_status` is not a successful memory demonstration. Confirm actual recalled content before claiming that the agent used past incidents.

## GET /incidents

Returns a short list of recent incidents held in the Python process for the demo. This is **not** the persistent Hindsight memory store and resets when the API restarts.
