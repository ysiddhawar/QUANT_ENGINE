# discipline/pre_trade_validator.py

from typing import Dict, Any
from discipline.strategy_registry import StrategyRegistry
from discipline.strictness_controller import StrictnessController


class PreTradeValidator:
    """
    Institutional Pre-Trade Risk & Discipline Validator.

    Purpose:
    - Enforces risk rules
    - Enforces regime filters
    - Enforces checklist compliance
    - Integrates strictness logic
    - Compatible with retail checklist + full HFT automation

    This layer sits BEFORE execution engine.
    """

    def __init__(
        self,
        strategy_registry: StrategyRegistry,
        strictness_controller: StrictnessController
    ):
        self.registry = strategy_registry
        self.strictness = strictness_controller

    # -------------------------------------------------
    # Main validation entry
    # -------------------------------------------------
    def validate(
        self,
        strategy_name: str,
        trade_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        trade_context expected format:

        {
            "risk_per_trade": float,
            "position_size": float,
            "leverage": float,
            "current_regime": str,
            "checklist_completed": bool,
            "slippage_pct": float,
            "spread_pct": float
        }
        """

        violations = {
            "risk_breach": False,
            "regime_blocked": False,
            "checklist_incomplete": False,
            "execution_violation": False
        }

        # -------------------------------------
        # 1. Risk Rule Enforcement
        # -------------------------------------
        risk_rules = self.registry.get_risk_rules(strategy_name)

        if risk_rules:
            if trade_context.get("risk_per_trade", 0) > risk_rules.get("max_risk_per_trade", float("inf")):
                violations["risk_breach"] = True

            if trade_context.get("position_size", 0) > risk_rules.get("max_position_size", float("inf")):
                violations["risk_breach"] = True

            if trade_context.get("leverage", 0) > risk_rules.get("max_leverage", float("inf")):
                violations["risk_breach"] = True

        # -------------------------------------
        # 2. Regime Filter Enforcement
        # -------------------------------------
        regime_filter = self.registry.get_regime_filter(strategy_name)
        allowed = regime_filter.get("allowed_regimes", [])

        if allowed:
            if trade_context.get("current_regime") not in allowed:
                violations["regime_blocked"] = True

        # -------------------------------------
        # 3. Checklist Validation
        # -------------------------------------
        if not trade_context.get("checklist_completed", False):
            violations["checklist_incomplete"] = True

        # -------------------------------------
        # 4. Execution Constraints
        # -------------------------------------
        execution_rules = self.registry.get_execution_constraints(strategy_name)

        if execution_rules:
            if trade_context.get("slippage_pct", 0) > execution_rules.get("max_slippage_pct", float("inf")):
                violations["execution_violation"] = True

            if trade_context.get("spread_pct", 0) > execution_rules.get("max_spread_pct", float("inf")):
                violations["execution_violation"] = True

        # -------------------------------------
        # 5. Strictness Enforcement
        # -------------------------------------
        strictness_result = self.strictness.evaluate(violations)

        return {
            "violations": violations,
            "decision": strictness_result
        }
