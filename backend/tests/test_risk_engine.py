import pytest
from backend.services.risk_engine import RiskEngine, Order, CarrierPerformance, ExternalSignals, RiskLevel, RiskConfig

def test_risk_high_vip_bad_weather():
    engine = RiskEngine()
    
    order = Order(
        order_id="ORD-001",
        customer_type="VIP",
        destination="NYC",
        promised_date="2023-10-25",
        ship_date="2023-10-20",
        current_carrier="FastShip",
        value=1000.0
    )
    
    carrier = CarrierPerformance(
        name="FastShip",
        reliability=0.5, # Low reliability
        avg_lead_time_days=2.0
    )
    
    signals = ExternalSignals(
        weather_severity=0.9, # Bad weather
        traffic_severity=0.8
    )
    
    # VIP factor 1.5 -> priority_risk 0.5
    # 0.3*0.9 + 0.2*0.8 + 0.3*0.5 + 0.2*0.5 = 0.27 + 0.16 + 0.15 + 0.10 = 0.68
    # Wait, let's check thresholds. Default High is 0.7.
    # Maybe I need to tweak values to ensure HIGH.
    # Let's make reliability even worse: 0.2 -> risk 0.8
    # 0.3*0.9 + 0.2*0.8 + 0.3*0.8 + 0.2*0.5 = 0.27 + 0.16 + 0.24 + 0.10 = 0.77 -> HIGH
    
    carrier.reliability = 0.2
    
    result = engine.compute_risk(order, carrier, signals)
    
    assert result.risk_level == RiskLevel.HIGH
    assert result.risk_score >= 0.7

def test_risk_low_standard_good_conditions():
    engine = RiskEngine()
    
    order = Order(
        order_id="ORD-002",
        customer_type="STANDARD",
        destination="LAX",
        promised_date="2023-10-25",
        ship_date="2023-10-20",
        current_carrier="ReliableShip",
        value=100.0
    )
    
    carrier = CarrierPerformance(
        name="ReliableShip",
        reliability=0.99,
        avg_lead_time_days=3.0
    )
    
    signals = ExternalSignals(
        weather_severity=0.0,
        traffic_severity=0.1
    )
    
    # Standard factor 1.0 -> priority_risk 0.0
    # 0.3*0.0 + 0.2*0.1 + 0.3*0.01 + 0.2*0.0 = 0.0 + 0.02 + 0.003 + 0 = 0.023 -> LOW
    
    result = engine.compute_risk(order, carrier, signals)
    
    assert result.risk_level == RiskLevel.LOW
    assert result.risk_score < 0.4
