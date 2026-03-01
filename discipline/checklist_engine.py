# discipline/checklist_engine.py

from typing import Dict, List, Any
from discipline.strategy_registry import StrategyRegistry


class ChecklistEngine:
    """
    Advanced Checklist Tracking Engine.

    Purpose:
    - Tracks checklist completion BEFORE trade
    - Tracks checklist re-validation AFTER trade
    - Stores behavioral discipline signals
    - Generates psychological diagnostics
    - Works for retail + institutional evaluation

    This does NOT block trades.
    It records behavioral truth.
    """

    def __init__(self, strategy_registry: StrategyRegistry):
        self.registry = strategy_registry

    # -------------------------------------------------
    # Validate checklist completion
    # -------------------------------------------------
    def evaluate_checklist(
        self,
        strategy_name: str,
        selected_items: List[str]
    ) -> Dict[str, Any]:

        expected = set(self.registry.get_checklist(strategy_name))
        selected = set(selected_items)

        missing = list(expected - selected)
        extra = list(selected - expected)

        completion_ratio = (
            len(selected & expected) / len(expected)
            if expected else 1.0
        )

        return {
            "expected_count": len(expected),
            "selected_count": len(selected),
            "completion_ratio": completion_ratio,
            "missing_items": missing,
            "unexpected_items": extra,
            "fully_completed": completion_ratio == 1.0
        }

    # -------------------------------------------------
    # Behavioral Drift Detector
    # -------------------------------------------------
    def detect_behavioral_drift(
        self,
        pre_trade_selection: List[str],
        post_trade_selection: List[str],
        strategy_name: str
    ) -> Dict[str, Any]:

        expected = set(self.registry.get_checklist(strategy_name))

        pre_set = set(pre_trade_selection)
        post_set = set(post_trade_selection)

        # Items that trader claimed pre-trade
        claimed_pre = pre_set & expected

        # Items admitted missing post-trade
        admitted_missing = expected - post_set

        psychological_flag = False

        # If trader claimed full checklist before
        # but admits missing after
        if len(pre_set) == len(expected) and admitted_missing:
            psychological_flag = True

        return {
            "claimed_pre_trade": list(claimed_pre),
            "admitted_missing_post_trade": list(admitted_missing),
            "behavioral_inconsistency": psychological_flag
        }
