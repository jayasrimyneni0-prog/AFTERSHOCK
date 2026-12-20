# Synthetic Incident Data for the Demo

These incidents are invented for demonstration. Do not present them as real customer or production incidents.

## Case 741 — database connection pool exhaustion

### First report
- Incident title: Database connection pool exhausted after deployment
- Service: payments-api
- Severity: high
- Symptoms: Requests intermittently time out while waiting for database connections after a deployment.
- Impact: Payment requests are delayed and checkout is affected.
- Attempted actions: Restarting the application restored service temporarily.

### Follow-up report
- Incident title: Repeated database connection timeouts
- Service: payments-api
- Severity: critical
- Symptoms: Connection pool is exhausted again; payment requests are failing. AFTERSHOCK DEMO CASE 741.
- Impact: Checkout failures are increasing.
- Attempted actions: The previous restart only helped temporarily.

### What the team should look for
The second report should retrieve the first report from Hindsight if the first retain succeeded, the same bank is used, and the recall query is relevant. The model should mention the earlier temporary restart as historical context and suggest careful diagnosis rather than treating that workaround as a proven fix.

## Case 852 — recurring worker queue backlog

### First report
- Incident title: Background job queue backlog
- Service: invoice-worker
- Severity: medium
- Symptoms: Jobs remain queued for longer than usual during peak processing.
- Impact: Invoice generation is delayed.
- Attempted actions: Increasing worker replicas reduced the backlog temporarily.

### Follow-up report
- Incident title: Invoice queue backlog returned
- Service: invoice-worker
- Severity: high
- Symptoms: Queue depth is growing again after a short improvement. AFTERSHOCK DEMO CASE 852.
- Impact: Customers are waiting for invoices.
- Attempted actions: Worker replicas were increased during the previous occurrence.

## Demo discipline

- Use one case at a time and keep the service name consistent.
- Use a distinctive case phrase to make recall easier to observe.
- Confirm the actual retrieved memory content in the API response.
- If Hindsight returns no memory, report that honestly and troubleshoot rather than manually inserting a fake memory into the UI.
