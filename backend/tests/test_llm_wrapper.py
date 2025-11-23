import pytest
import json
from backend.services.llm_prescriptive_client import LLMPrescriptiveClient, PrescriptiveContext, RiskLevel

@pytest.fixture
def mock_context():
    return PrescriptiveContext(
        order_id="ORD-1",
        customer_type="VIP",
        destination="NYC",
        promised_date="2023-10-25",
        ship_date="2023-10-20",
        current_carrier="OldCarrier",
        value=1000.0,
        risk_score=0.8,
        risk_level=RiskLevel.HIGH,
        risk_factors={},
        carriers=[],
        warehouses=[]
    )

def test_generate_options_success(monkeypatch, mock_context):
    client = LLMPrescriptiveClient(system_prompt="test")
    
    mock_response = json.dumps({
        "options": [
            {
                "type": "FASTEST",
                "ETA": "2 days",
                "cost_change": "+20%",
                "action": "Air",
                "carrier": "FastAir",
                "reason": "Fast"
            }
        ],
        "confidence": 0.88
    })
    
    monkeypatch.setattr(client, "_call_llm_api", lambda s, u: mock_response)
    
    result = client.generate_options(mock_context)
    
    assert len(result.options) == 1
    assert result.confidence == 0.88
    assert result.options[0].type == "FASTEST"
    assert result.options[0].eta_days == 2.0
    assert result.options[0].cost_change_pct == 0.20

def test_generate_options_invalid_json(monkeypatch, mock_context):
    client = LLMPrescriptiveClient(system_prompt="test")
    
    monkeypatch.setattr(client, "_call_llm_api", lambda s, u: "INVALID JSON")
    
    with pytest.raises(ValueError):
        client.generate_options(mock_context)
