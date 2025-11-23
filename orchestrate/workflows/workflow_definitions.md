# Workflow: Risk Scanner Agent

**Trigger**: Scheduled (Hourly)

## Steps
1.  **Call Skill**: `GetActiveOrders` -> returns `orders_list`
2.  **Loop** over `orders_list`:
    a.  **Call Skill**: `GetExternalSignals` (for order destination)
    b.  **Call Skill**: `EvaluateRisk`
    c.  **Condition**: If `risk_level == HIGH`:
        i.  **Trigger Workflow**: `Mitigation Planner Agent` (pass `order`, `risk`)

---

# Workflow: Mitigation Planner Agent

**Trigger**: Event (High Risk Order Detected)

## Steps
1.  **Call Skill**: `GetCarriersAndWarehouses`
2.  **Call Skill**: `GeneratePrescriptivePlan` (watsonx.ai) -> returns `options`
3.  **Call Skill**: `ApplyPolicyDecision` -> returns `decision`
4.  **Condition**:
    a.  If `decision.requires_approval == True`:
        i.  **User Task**: Assign to "Manager" role for approval.
        ii. **Wait** for approval.
    b.  Else:
        i.  **Proceed** automatically.
5.  **Trigger Workflow**: `Execution Agent` (pass `decision.selected_option`)

---

# Workflow: Execution Agent

**Trigger**: Event (Plan Approved)

## Steps
1.  **Call Skill**: `ExecuteActionPlan`
2.  **Call Skill**: `LogAuditRecord`
3.  **Notify**: Send email to Customer and Slack to Ops Team.
