# discipline/post_trade_validator.py

from typing import Dict, Any
from discipline.strategy_registry import StrategyRegistry


class PostTradeValidator:
    """
    Institutional Post-Trade Discipline & Integrity Validator.

    Purpose:
    - Detects rule violations AFTER trade
    - Detects SL/TP modification
    - Detects early exits
    - Detects size scaling inconsistency
    - Detects execution drift (slippage spike)
    - Generates behavioral discipline signals

    Compatible with:
    - Retail manual trading
    - Semi-automated systems
    - Fully automated HFT pipelines
    """

    def __init__(self, strategy_registry: StrategyRegistry):
        self.registry = strategy_registry

    # -------------------------------------------------
    # Main post-trade validation
    # -------------------------------------------------
    def validate(
        self,
        strategy_name: str,
        trade_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        trade_data format:

        {
            "entry_price": float,
            "exit_price": float,
            "planned_stop": float,
            "planned_target": float,
            "actual_stop_modified": bool,
            "actual_target_modified": bool,
            "exit_reason": str,  # 'stop', 'target', 'manual', 'timeout'
            "slippage_pct": float,
            "position_size": float,
            "scaled_position": bool
        }
        """

        violations = {
            "stop_modified": False,
            "target_modified": False,
            "manual_exit": False,
            "size_scaled": False,
            "execution_drift": False
        }

        # -------------------------------------
        # Stop / Target Modification Detection
        # -------------------------------------
        if trade_data.get("actual_stop_modified", False):
            violations["stop_modified"] = True

        if trade_data.get("actual_target_modified", False):
            violations["target_modified"] = True

        # -------------------------------------
        # Manual Exit Detection
        # -------------------------------------
        if trade_data.get("exit_reason") == "manual":
            violations["manual_exit"] = True

        # -------------------------------------
        # Position Scaling Detection
        # -------------------------------------
        if trade_data.get("scaled_position", False):
            violations["size_scaled"] = True

        # -------------------------------------
        # Execution Drift Check
        # -------------------------------------
        execution_rules = self.registry.get_execution_constraints(strategy_name)

        if execution_rules:
            if trade_data.get("slippage_pct", 0) > execution_rules.get("max_slippage_pct", float("inf")):
                violations["execution_drift"] = True

        # -------------------------------------
        # Discipline Score Signal
        # -------------------------------------
        violation_count = sum(violations.values())

        discipline_score = max(0.0, 1.0 - (violation_count / len(violations)))

        return {
            "violations": violations,
            "discipline_score": discipline_score
        }
