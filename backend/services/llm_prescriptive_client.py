from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ValidationError
import json
from backend.services.policy_engine import MitigationOption, ActionType
from backend.services.risk_engine import RiskLevel

@dataclass
class PrescriptiveContext:
    order_id: str
    customer_type: str
    destination: str
    promised_date: str
    ship_date: str
    current_carrier: str
    value: float
    risk_score: float
    risk_level: RiskLevel
    risk_factors: Dict[str, Any]
    carriers: List[Dict[str, Any]]
    warehouses: List[Dict[str, Any]]

class LLMRawOption(BaseModel):
    type: ActionType
    ETA: str
    cost_change: str
    action: str
    carrier: Optional[str] = None
    warehouse: Optional[str] = None
    reason: str

class LLMRawResponse(BaseModel):
    options: List[LLMRawOption]
    confidence: float

@dataclass
class LLMOptionsResult:
    options: List[MitigationOption]
    confidence: float

class LLMPrescriptiveClient:
    def __init__(self, system_prompt: str, model_id: str = "ibm/granite-13b-instruct"):
        self.system_prompt = system_prompt
        self.model_id = model_id

    def generate_options(self, context: PrescriptiveContext) -> LLMOptionsResult:
        user_prompt = self._build_user_prompt(context)
        raw_json = self._call_llm_api(self.system_prompt, user_prompt)
        
        try:
            parsed_data = self._safe_parse_json(raw_json)
            validated_response = LLMRawResponse(**parsed_data)
        except (json.JSONDecodeError, ValidationError) as e:
            raise ValueError(f"Failed to parse LLM response: {e}")

        mitigation_options = []
        for raw_opt in validated_response.options:
            mitigation_options.append(self._to_mitigation_option(raw_opt))

        return LLMOptionsResult(
            options=mitigation_options,
            confidence=validated_response.confidence
        )

    def _build_user_prompt(self, ctx: PrescriptiveContext) -> str:
        # In a real app, this would serialize the context into a prompt string
        return f"Analyze order {ctx.order_id} with risk {ctx.risk_level}"

    def _call_llm_api(self, system_prompt: str, user_prompt: str) -> str:
        # Mocked response for now
        return json.dumps({
            "options": [
                {
                    "type": "FASTEST",
                    "ETA": "1 day",
                    "cost_change": "+40%",
                    "action": "Switch to Air",
                    "carrier": "AirExpress",
                    "reason": "Fastest route"
                },
                {
                    "type": "BALANCED",
                    "ETA": "3 days",
                    "cost_change": "+10%",
                    "action": "Switch to Truck",
                    "carrier": "GroundLogistics",
                    "reason": "Good balance"
                },
                {
                    "type": "CHEAPEST",
                    "ETA": "5 days",
                    "cost_change": "-5%",
                    "action": "Wait for consolidation",
                    "reason": "Cheapest"
                }
            ],
            "confidence": 0.95
        })

    def _safe_parse_json(self, raw_json: str) -> Dict[str, Any]:
        # Simple wrapper, could handle markdown code blocks if needed
        return json.loads(raw_json)

    def _to_mitigation_option(self, raw: LLMRawOption) -> MitigationOption:
        # Parse cost change "+40%" -> 0.40
        cost_str = raw.cost_change.replace("%", "").strip()
        cost_val = float(cost_str) / 100.0
        
        # Parse ETA "1 day" -> 1.0
        eta_val = self._parse_eta_to_days(raw.ETA)

        return MitigationOption(
            type=raw.type,
            eta_days=eta_val,
            cost_change_pct=cost_val,
            carrier=raw.carrier or "",
            warehouse=raw.warehouse or "",
            action=raw.action,
            reason=raw.reason
        )

    def _parse_eta_to_days(self, eta_str: str) -> float:
        # Very simple parser
        try:
            return float(eta_str.split()[0])
        except:
            return 0.0
