import pytest
from backend.services.policy_engine import PolicyEngine, MitigationOption, PolicyConfig

def test_policy_vip_fastest_within_cap():
    engine = PolicyEngine()
    
    options = [
        MitigationOption(type="FASTEST", eta_days=1.0, cost_change_pct=0.4, carrier="A", warehouse="W1", action="Air", reason="Fast"),
        MitigationOption(type="CHEAPEST", eta_days=5.0, cost_change_pct=0.05, carrier="B", warehouse="W1", action="Ground", reason="Cheap"),
    ]
    
    # VIP cap is 0.5. FASTEST is 0.4 <= 0.5. Should select FASTEST.
    decision = engine.decide("VIP", options, llm_confidence=0.9)
    
    assert decision.selected_option.type == "FASTEST"
    assert decision.requires_approval is True # Default VIP requires approval

def test_policy_standard_balanced_within_cap():
    engine = PolicyEngine()
    
    options = [
        MitigationOption(type="FASTEST", eta_days=1.0, cost_change_pct=0.4, carrier="A", warehouse="W1", action="Air", reason="Fast"),
        MitigationOption(type="BALANCED", eta_days=3.0, cost_change_pct=0.15, carrier="C", warehouse="W1", action="Truck", reason="Balanced"),
    ]
    
    # Standard cap is 0.2. FASTEST 0.4 > 0.2 (filtered out). BALANCED 0.15 <= 0.2.
    # Should select BALANCED.
    decision = engine.decide("STANDARD", options, llm_confidence=0.9)
    
    assert decision.selected_option.type == "BALANCED"
    assert decision.auto_executable is True # High confidence -> auto

def test_policy_no_valid_options():
    engine = PolicyEngine()
    options = [
        MitigationOption(type="FASTEST", eta_days=1.0, cost_change_pct=0.9, carrier="A", warehouse="W1", action="Air", reason="Fast"),
    ]
    # Standard cap 0.2. Option 0.9. No valid options.
    with pytest.raises(ValueError):
        engine.decide("STANDARD", options, llm_confidence=0.9)
