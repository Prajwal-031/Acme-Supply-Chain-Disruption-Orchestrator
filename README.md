# Acme Supply Chain Disruption Orchestrator (IBM watsonx Orchestrate)

## 1. Overview
The **Acme Supply Chain Disruption Orchestrator** is an agentic AI solution built for SMEs to proactively manage supply chain risks. Unlike traditional dashboards that only warn of delays, this system acts as a digital operations manager: it predicts risks, prescribes mitigation options using **IBM watsonx.ai**, and orchestrates end-to-end execution via **IBM watsonx Orchestrate**.

## 2. Problem
- **Late Deliveries**: SMEs often miss SLA commitments for VIP customers due to weather, traffic, or carrier issues.
- **Manual Triage**: Planners waste hours manually checking spreadsheets and calling carriers.
- **Disconnected Systems**: Decisions are made in isolation, without updating all relevant stakeholders.

## 3. Solution
The solution features three autonomous agents:
1.  **Risk Scanner Agent**: Continuously monitors orders and external signals (weather, traffic) to detect high-risk shipments.
2.  **Mitigation Planner Agent**: Uses **watsonx.ai** to generate 3 prescriptive options (Fastest, Cheapest, Balanced) and applies business policies to select the best one.
3.  **Execution Agent**: Executes the approved plan, updates carriers, notifies customers, and logs every action for auditability.

## 4. IBM Technology Used
-   **IBM watsonx Orchestrate**: The core engine managing the agentic workflows, skills, and human-in-the-loop approvals.
-   **IBM watsonx.ai**: Provides the LLM reasoning to generate structured mitigation plans and draft stakeholder communications.
-   **(Optional) IBM Cloudant**: For scalable storage of orders, carrier data, and audit logs.

## 5. Repository Structure
-   `backend/`: FastAPI backend hosting the logic, risk engine, and policy engine.
-   `orchestrate/`: Definitions of Skills and Workflows for IBM watsonx Orchestrate.
-   `docs/`: Detailed architecture, integration guides, and demo scripts.
-   `ui/`: Mockups and assets for the frontend.

## 6. How to Run (Simplified)
1.  **Start the Backend**:
    ```bash
    python -m uvicorn backend.api.server:app --reload
    ```
    The API will be available at `http://localhost:8000`.

2.  **Access the UI**:
    -   Landing Page: `http://localhost:8000/`
    -   Admin Dashboard: `http://localhost:8000/dashboard`
    -   Agent Console: `http://localhost:8000/agent`

3.  **Configure Orchestrate**:
    -   Import the OpenAPI spec from `http://localhost:8000/api/openapi.json` into IBM watsonx Orchestrate.
    -   Map the skills as defined in `docs/ORCHESTRATE_INTEGRATION.md`.

## 7. Demo Scenario
**Scenario**: A VIP order (AC-1001) destined for Mumbai is at risk due to heavy rain.
1.  **Detect**: Risk Scanner identifies High Risk (Score: 0.78).
2.  **Plan**: Mitigation Planner proposes "Switch to AirExpress" (Fastest).
3.  **Approve**: Manager approves the cost increase to protect the VIP SLA.
4.  **Execute**: Execution Agent updates the carrier and notifies the customer.

## 8. Limitations & Future Work
-   **Current**: Uses mock data and simulated carrier APIs for the hackathon.
-   **Future**: Integrate real-time carrier APIs (FedEx/DHL), implement ML-based risk models, and add multi-tenant support for SaaS deployment.
