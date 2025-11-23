from fastapi.testclient import TestClient
from backend.api.server import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_risk_evaluate():
    payload = {
        "order": {
            "order_id": "O1", "customer_type": "VIP", "destination": "NYC",
            "promised_date": "2023-10-25", "ship_date": "2023-10-20",
            "current_carrier": "C1", "value": 100.0
        },
        "carrier": {
            "name": "C1", "reliability": 0.9, "avg_lead_time_days": 2.0, "cost_multiplier": 1.0
        },
        "signals": {
            "weather_severity": 0.1, "traffic_severity": 0.1, "route_disruption": False
        }
    }
    response = client.post("/risk/evaluate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "risk_score" in data
    assert "risk_level" in data

def test_policy_decide():
    payload = {
        "customer_type": "VIP",
        "llm_confidence": 0.9,
        "options": [
            {
                "type": "FASTEST", "eta_days": 1.0, "cost_change_pct": 0.1,
                "carrier": "A", "warehouse": "W", "action": "Air", "reason": "Fast"
            }
        ]
    }
    response = client.post("/policy/decide", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["selected_option"]["type"] == "FASTEST"
    assert data["requires_approval"] is True

def test_plan_prescriptive():
    payload = {
        "order": {
            "order_id": "O1", "customer_type": "VIP", "destination": "NYC",
            "promised_date": "2023-10-25", "ship_date": "2023-10-20",
            "current_carrier": "C1", "value": 100.0
        },
        "risk": {
            "risk_score": 0.8, "risk_level": "HIGH", "factors": {}
        },
        "carriers": [],
        "warehouses": []
    }
    response = client.post("/plan/prescriptive", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["options"]) == 3
    assert data["confidence"] > 0.0
