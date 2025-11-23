# Skill: GetActiveOrders

**Type**: HTTP Import
**Endpoint**: `GET /orders/active`
**Description**: Fetches a list of all currently active customer orders.

## Input
*None*

## Output
- `orders`: Array of Order objects (id, customer_type, destination, etc.)

---

# Skill: EvaluateRisk

**Type**: HTTP Import
**Endpoint**: `POST /risk/evaluate`
**Description**: Calculates the risk score for a specific order based on external signals.

## Input
- `order`: Order object
- `carrier`: Carrier object
- `signals`: ExternalSignals object

## Output
- `risk_score`: Float (0.0 - 1.0)
- `risk_level`: String (LOW, MEDIUM, HIGH)
- `reasons`: List of strings

---

# Skill: GeneratePrescriptivePlan

**Type**: HTTP Import
**Endpoint**: `POST /plan/prescriptive`
**Description**: Uses watsonx.ai to generate mitigation options.

## Input
- `order`: Order object
- `risk`: Risk result object
- `carriers`: List of available carriers

## Output
- `options`: List of MitigationOption objects (Fastest, Cheapest, Balanced)
- `explanation`: String

---

# Skill: ExecuteActionPlan

**Type**: HTTP Import
**Endpoint**: `POST /action/execute`
**Description**: Executes the selected mitigation option.

## Input
- `order_id`: String
- `selected_option`: MitigationOption object

## Output
- `status`: String
- `updated_order`: Object
- `notifications`: Object
