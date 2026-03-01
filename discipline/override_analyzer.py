# discipline/override_analyzer.py

from typing import List, Dict, Any
import numpy as np


class OverrideAnalyzer:
    """
    Institutional Override Behavior Analyzer.

    Purpose:
    - Detects override abuse patterns
    - Quantifies override severity
    - Identifies:
        • Risk escalation overrides
        • Stop widening bias
        • Profit-cutting behavior
        • Parameter drift over time
    - Output:
        Structured behavioral override profile
    """

    # -----------------------------------------------------
    # Analyze override history
    # -----------------------------------------------------
    def analyze(self, override_log: List[Dict[str, Any]]) -> Dict[str, Any]:

        if not override_log:
            return {}

        total_overrides = len(override_log)

        stop_widen_count = 0
        profit_cut_count = 0
        risk_increase_count = 0

        deltas = []

        for event in override_log:
            override_type = event.get("override_type")
            delta = event.get("delta")

            if delta is not None:
                deltas.append(delta)

            # Stop widening (risk increase)
            if override_type == "stop_loss" and delta is not None and delta < 0:
                stop_widen_count += 1

            # Early profit cutting
            if override_type == "take_profit" and delta is not None and delta < 0:
                profit_cut_count += 1

            # Position size escalation
            if override_type == "position_size" and delta is not None and delta > 0:
                risk_increase_count += 1

        avg_override_delta = float(np.mean(deltas)) if deltas else 0.0

        severity_score = float(np.tanh(total_overrides / 10))

        return {
            "total_overrides": total_overrides,
            "stop_widening_events": stop_widen_count,
            "profit_cutting_events": profit_cut_count,
            "risk_increase_events": risk_increase_count,
            "average_delta": avg_override_delta,
            "severity_score": severity_score
        }
