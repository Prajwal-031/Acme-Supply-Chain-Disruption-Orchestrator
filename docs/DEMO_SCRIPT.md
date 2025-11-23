# Demo Script - Acme Supply Chain Disruption Orchestrator

## Setup
1.  Ensure backend is running: `python -m uvicorn backend.api.server:app --reload`
2.  Open Landing Page: `http://localhost:8000/`

## Step 1: Show the Problem
-   Navigate to **Orders** page (`/ui/orders`).
-   Highlight **Order AC-1001**:
    -   **Customer**: VIP
    -   **Destination**: Mumbai
    -   **Promised Date**: Tight deadline.

## Step 2: Trigger Risk Scanner
-   (Simulated via Agent Console on Landing Page)
-   Click **"Scan active shipments..."** prompt.
-   **Observation**:
    -   Agent reports **High Risk** for AC-1001.
    -   Reason: "Heavy Rain in Mumbai" (Weather Severity: 0.9).

## Step 3: Mitigation Planning
-   Click **"Generate mitigation options..."** prompt.
-   **Observation**:
    -   Agent presents 3 options:
        1.  **Fastest**: AirExpress (1 day, +$500)
        2.  **Cheapest**: TruckCo (5 days, +$0)
        3.  **Balanced**: OceanLine (Delayed)
    -   Agent recommends **Fastest** because the customer is **VIP** and the cost is within the 15% cap.

## Step 4: Execution & Audit
-   Click **"Execute plan..."** prompt.
-   **Observation**:
    -   Agent confirms execution.
    -   Navigate to **Dashboard** or **Orders** page to see status change to `MITIGATED`.
    -   Navigate to **Audit Log** (simulated) to show the record of the decision.

## Step 5: Conclusion
-   Summarize how the system protected the VIP relationship without manual intervention, while maintaining full governance.
