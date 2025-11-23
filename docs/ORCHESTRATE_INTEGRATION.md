# IBM watsonx Orchestrate Integration

This document details how **IBM watsonx Orchestrate** is utilized as the central nervous system of the Acme Supply Chain Disruption Orchestrator.

## 1. Agents & Workflows

We define three distinct, collaborating agents:

### Agent 1: Risk Scanner
-   **Trigger**: Scheduled (e.g., every hour) or Manual.
-   **Logic**: Fetches active orders -> Checks external signals -> Calculates Risk.
-   **Output**: Flags orders with `RiskLevel = HIGH`.

### Agent 2: Mitigation Planner
-   **Trigger**: Event-based (when Risk Scanner flags an order).
-   **Logic**:
    1.  Calls `GetCarriersAndWarehouses` for available resources.
    2.  Calls `GeneratePrescriptivePlan` (watsonx.ai) to get options.
    3.  Calls `ApplyPolicyDecision` to select the best option.
    4.  **Decision Point**:
        -   If `RequiresApproval = True`: Route to Human Manager.
        -   Else: Auto-approve.
-   **Output**: An approved `MitigationPlan`.

### Agent 3: Execution Agent
-   **Trigger**: Approval of a Mitigation Plan.
-   **Logic**:
    1.  Calls `ExecuteActionPlan` (updates DB, notifies carrier).
    2.  Sends notifications (Email/Slack).
    3.  Calls `LogAuditRecord`.

## 2. Skills Definition

The agents utilize the following **HTTP Skills**, mapped to the FastAPI backend:

| Skill Name | Endpoint | Description |
| :--- | :--- | :--- |
| `GetActiveOrders` | `GET /orders/active` | Fetches open orders. |
| `GetExternalSignals` | `POST /signals/by-destination` | Gets weather/traffic data. |
| `EvaluateRisk` | `POST /risk/evaluate` | Computes risk score. |
| `GetCarriers` | `GET /reference/carriers...` | Gets carrier options. |
| `GeneratePlan` | `POST /plan/prescriptive` | Calls LLM for options. |
| `ApplyPolicy` | `POST /policy/decide` | Selects best option. |
| `ExecuteAction` | `POST /action/execute` | Commits the change. |
| `LogAudit` | `POST /audit/log` | Writes to audit trail. |

## 3. AI Governance
-   **Sandboxed LLM**: The LLM (watsonx.ai) is never given direct write access to the database. It only *proposes* options.
-   **Strict Validation**: The backend validates the LLM's JSON output against a Pydantic schema before passing it to the Policy Engine.
-   **Policy Guardrails**: Even if the LLM suggests a costly option, the Policy Engine will reject it if it violates the cost cap, ensuring deterministic safety.
