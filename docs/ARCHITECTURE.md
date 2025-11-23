# Architecture - Acme Supply Chain Disruption Orchestrator

## 1. High-Level Architecture

The solution follows a layered enterprise architecture, ensuring separation of concerns between prediction, reasoning, and execution.

```mermaid
graph TD
    subgraph "External Data"
        Weather[Weather API]
        Traffic[Traffic API]
        Carrier[Carrier Systems]
    end

    subgraph "Backend Services (FastAPI)"
        RiskEngine[Risk Engine]
        PolicyEngine[Policy Engine]
        LLMWrapper[LLM Wrapper]
        DB[(Data Store)]
    end

    subgraph "IBM watsonx"
        WXAI[watsonx.ai (LLM)]
        WXO[watsonx Orchestrate]
    end

    subgraph "Users"
        Planner[Operations Planner]
        Manager[Approver]
        Customer[VIP Customer]
    end

    External Data --> RiskEngine
    RiskEngine --> WXO
    WXO --> LLMWrapper
    LLMWrapper --> WXAI
    WXAI --> LLMWrapper
    LLMWrapper --> PolicyEngine
    PolicyEngine --> WXO
    WXO --> Manager
    Manager --> WXO
    WXO --> Carrier
    WXO --> Customer
```

## 2. Component Descriptions

### Data & Integration Layer
-   **FastAPI Backend**: Acts as the gateway for all data and logic.
-   **Mock Data Store**: Currently in-memory (for hackathon), designed to be replaced by IBM Cloudant or PostgreSQL.

### Analytics & Model Layer
-   **Risk Engine**: A deterministic rule-based engine (extensible to ML) that calculates a `RiskScore` (0-1) based on weather, traffic, and carrier reliability.

### Decision & Policy Layer
-   **Policy Engine**: Enforces business rules such as:
    -   *Cost Cap*: Do not approve mitigations costing >15% more unless VIP.
    -   *SLA*: Never propose an option that misses the promised date for VIPs.
-   **LLM Wrapper**: Interacts with **watsonx.ai** to generate human-readable mitigation plans and structured JSON options.

### Orchestration Layer (IBM watsonx Orchestrate)
-   **Risk Scanner Agent**: Periodically triggers risk evaluation.
-   **Mitigation Planner Agent**: Orchestrates the planning and approval process.
-   **Execution Agent**: Handles the "last mile" of updating systems and notifying stakeholders.

## 3. Security & Governance

### RBAC (Role-Based Access Control)
-   **Planner**: Can view risks and proposed plans.
-   **Manager**: Required to approve high-cost or high-risk mitigations.
-   **System**: Automated execution allowed only for low-risk/low-cost scenarios.

### Audit Trail
Every decision is logged with:
-   `Timestamp`
-   `Order ID`
-   `Risk Score`
-   `Selected Mitigation`
-   `Approver ID` (or "SYSTEM" if automated)
-   `LLM Confidence Score`

## 4. Extensibility & Multi-Tenancy
-   **Multi-Tenant Ready**: The data model supports `tenant_id` to isolate data for multiple SME customers.
-   **Pluggable Models**: The Risk Engine interface allows swapping the rule-based logic for a trained ML model without changing the orchestration flow.
-   **Generic Actions**: The `ExecuteAction` skill supports a generic schema, allowing new mitigation types (e.g., "Split Shipment") to be added easily.
