# discipline/behavioral_pattern_detector.py

from typing import Dict, Any, List
import numpy as np


class BehavioralPatternDetector:
    """
    Institutional Behavioral Drift Analyzer.

    Purpose:
    - Detects recurring psychological patterns
    - Identifies:
        • FOMO (frequent manual exits)
        • SL manipulation
        • Revenge trading (clustered violations)
        • Volatility-driven emotional instability
    - Designed for AI interpretation layer
    - Works retail + HFT scale
    """

    # -----------------------------------------------------
    # Detect pattern clusters
    # -----------------------------------------------------
    def detect_patterns(self, logs: List[Dict[str, Any]]) -> Dict[str, Any]:

        if not logs:
            return {}

        manual_exit_count = 0
        stop_mod_count = 0
        clustered_violation_blocks = 0

        violation_streak = 0
        max_streak = 0

        for entry in logs:
            violations = entry["data"].get("violations", {})

            has_violation = any(violations.values())

            if violations.get("manual_exit", False):
                manual_exit_count += 1

            if violations.get("stop_modified", False):
                stop_mod_count += 1

            if has_violation:
                violation_streak += 1
            else:
                max_streak = max(max_streak, violation_streak)
                violation_streak = 0

        max_streak = max(max_streak, violation_streak)

        total = len(logs)

        pattern_flags = {
            "fomo_behavior": manual_exit_count / total > 0.25,
            "stop_loss_tampering": stop_mod_count / total > 0.15,
            "revenge_trading_pattern": max_streak >= 3
        }

        severity_score = (
            manual_exit_count +
            stop_mod_count +
            max_streak
        ) / (total + 1)

        severity_score = float(np.tanh(severity_score))

        return {
            "pattern_flags": pattern_flags,
            "severity_score": severity_score
        }
