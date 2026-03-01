# discipline/discipline_score_engine.py

from typing import Dict, Any, List
import numpy as np


class DisciplineScoreEngine:
    """
    Institutional Behavioral Scoring Engine.

    Purpose:
    - Converts raw violation logs into structured discipline scores
    - Applies weighted penalty logic
    - Adaptive to violation frequency
    - Supports retail + HFT workflows
    - Outputs normalized discipline index (0–1)

    Designed for:
    - Prop evaluation scoring
    - AI behavioral coaching
    - Capital throttling triggers
    """

    def __init__(self, violation_weights: Dict[str, float] = None):
        """
        violation_weights example:
        {
            "stop_modified": 1.0,
            "target_modified": 0.7,
            "manual_exit": 1.2,
            "size_scaled": 0.8,
            "execution_drift": 1.5
        }
        """

        self.violation_weights = violation_weights or {}

    # -----------------------------------------------------
    # Core scoring function
    # -----------------------------------------------------
    def compute_score(self, logs: List[Dict[str, Any]]) -> Dict[str, Any]:

        if not logs:
            return {
                "discipline_index": 1.0,
                "violation_density": 0.0
            }

        weighted_penalty = 0.0
        total_events = len(logs)

        for entry in logs:
            violations = entry["data"].get("violations", {})
            for violation_name, occurred in violations.items():
                if occurred:
                    weight = self.violation_weights.get(violation_name, 1.0)
                    weighted_penalty += weight

        violation_density = weighted_penalty / total_events

        # Adaptive normalization
        discipline_index = float(np.exp(-violation_density))

        discipline_index = max(0.0, min(1.0, discipline_index))

        return {
            "discipline_index": discipline_index,
            "violation_density": violation_density
        }
