from dataclasses import dataclass
from typing import List, Optional, Literal
from enum import Enum

ActionType = Literal["FASTEST", "CHEAPEST", "BALANCED"]

@dataclass
class PolicyConfig:
    max_cost_increase_vip: float = 0.50  # 50%
    max_cost_increase_standard: float = 0.20 # 20%
    min_confidence_for_auto: float = 0.85
    require_approval_for_vip: bool = True

@dataclass
class MitigationOption:
    type: ActionType
    eta_days: float
    cost_change_pct: float # e.g. 0.15 for +15%
    carrier: str
    warehouse: str
    action: str
    reason: str

@dataclass
class MitigationDecision:
    selected_option: Optional[MitigationOption]
    requires_approval: bool
    reason: str
    auto_executable: bool

class PolicyEngine:
    def __init__(self, config: Optional[PolicyConfig] = None):
        self.config = config or PolicyConfig()

    def decide(self, customer_type: str, options: List[MitigationOption], llm_confidence: float) -> MitigationDecision:
        if not options:
            raise ValueError("No options provided")

        # Filter options by cost cap
        cap = self.config.max_cost_increase_vip if customer_type == "VIP" else self.config.max_cost_increase_standard
        valid_options = [opt for opt in options if opt.cost_change_pct <= cap]

        if not valid_options:
            # Fallback: if no options fit cap, maybe just pick cheapest? 
            # Or raise error as per prompt "If nothing fits, raise ValueError"
            raise ValueError("No options within cost constraints")

        selected = None
        
        if customer_type == "VIP":
            # Prefer FASTEST, then BALANCED, then CHEAPEST
            # Sort by priority
            def sort_key(opt):
                if opt.type == "FASTEST": return 0
                if opt.type == "BALANCED": return 1
                if opt.type == "CHEAPEST": return 2
                return 3
            
            valid_options.sort(key=sort_key)
            selected = valid_options[0]
            
            requires_approval = self.config.require_approval_for_vip
            auto_executable = not requires_approval # If approval required, not auto executable
            
        else: # STANDARD
            # Prefer BALANCED, then CHEAPEST, then FASTEST
            def sort_key(opt):
                if opt.type == "BALANCED": return 0
                if opt.type == "CHEAPEST": return 1
                if opt.type == "FASTEST": return 2
                return 3
            
            valid_options.sort(key=sort_key)
            selected = valid_options[0]
            
            # Auto execution logic
            if llm_confidence >= self.config.min_confidence_for_auto:
                requires_approval = False
                auto_executable = True
            else:
                requires_approval = True
                auto_executable = False

        return MitigationDecision(
            selected_option=selected,
            requires_approval=requires_approval,
            reason=f"Selected {selected.type} option based on policy for {customer_type}",
            auto_executable=auto_executable
        )
