from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict, Any

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

@dataclass
class Order:
    order_id: str
    customer_type: str  # "VIP" or "STANDARD"
    destination: str
    promised_date: str
    ship_date: str
    current_carrier: str
    value: float

@dataclass
class CarrierPerformance:
    name: str
    reliability: float  # 0.0 to 1.0
    avg_lead_time_days: float
    cost_multiplier: float = 1.0

@dataclass
class ExternalSignals:
    weather_severity: float  # 0.0 to 1.0
    traffic_severity: float  # 0.0 to 1.0
    route_disruption: bool = False

@dataclass
class RiskConfig:
    weight_weather: float = 0.3
    weight_traffic: float = 0.2
    weight_reliability: float = 0.3
    weight_priority: float = 0.2
    threshold_medium: float = 0.4
    threshold_high: float = 0.7
    vip_priority_factor: float = 1.5
    standard_priority_factor: float = 1.0

@dataclass
class RiskResult:
    order_id: str
    risk_score: float
    risk_level: RiskLevel
    factors: Dict[str, Any]

class RiskEngine:
    def __init__(self, config: Optional[RiskConfig] = None):
        self.config = config or RiskConfig()

    def compute_risk(self, order: Order, carrier: CarrierPerformance, signals: ExternalSignals) -> RiskResult:
        # Factors
        weather_score = signals.weather_severity
        traffic_score = signals.traffic_severity
        reliability_risk = 1.0 - carrier.reliability
        
        priority_factor = self.config.vip_priority_factor if order.customer_type == "VIP" else self.config.standard_priority_factor
        # Normalize priority risk: if priority > 1, it increases risk (higher stakes)
        # Let's say priority risk is (priority_factor - 1.0) normalized roughly.
        # Or just use the formula: w_priority * (priority_factor - 1)
        priority_risk = max(0.0, priority_factor - 1.0)

        score = (
            self.config.weight_weather * weather_score +
            self.config.weight_traffic * traffic_score +
            self.config.weight_reliability * reliability_risk +
            self.config.weight_priority * priority_risk
        )
        
        # Cap score at 1.0
        score = min(1.0, score)

        if score >= self.config.threshold_high:
            level = RiskLevel.HIGH
        elif score >= self.config.threshold_medium:
            level = RiskLevel.MEDIUM
        else:
            level = RiskLevel.LOW

        factors = {
            "weather_score": weather_score,
            "traffic_score": traffic_score,
            "reliability_risk": reliability_risk,
            "priority_risk": priority_risk,
            "weighted_score": score
        }

        return RiskResult(
            order_id=order.order_id,
            risk_score=score,
            risk_level=level,
            factors=factors
        )
