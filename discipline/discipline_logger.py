# discipline/discipline_logger.py

from typing import Dict, Any, List
from datetime import datetime


class DisciplineLogger:
    """
    Institutional Behavioral Tracking Engine.

    Purpose:
    - Stores discipline violations
    - Tracks behavioral drift
    - Aggregates psychological signals
    - Enables AI behavioral interpretation
    - Supports prop firm evaluation & certification scoring

    This layer stores structured behavioral metadata.
    """

    def __init__(self):
        self.logs: List[Dict[str, Any]] = []

    # -------------------------------------------------
    # Log event
    # -------------------------------------------------
    def log_event(
        self,
        strategy_name: str,
        phase: str,  # 'pre' or 'post'
        validation_output: Dict[str, Any]
    ) -> None:

        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "strategy": strategy_name,
            "phase": phase,
            "data": validation_output
        }

        self.logs.append(record)

    # -------------------------------------------------
    # Retrieve logs
    # -------------------------------------------------
    def get_logs(self) -> List[Dict[str, Any]]:
        return self.logs

    # -------------------------------------------------
    # Aggregate discipline metrics
    # -------------------------------------------------
    def aggregate_statistics(self) -> Dict[str, Any]:

        if not self.logs:
            return {}

        total = len(self.logs)

        violation_counts = {}

        for entry in self.logs:
            violations = entry["data"].get("violations", {})
            for key, value in violations.items():
                if value:
                    violation_counts[key] = violation_counts.get(key, 0) + 1

        violation_rates = {
            k: v / total
            for k, v in violation_counts.items()
        }

        return {
            "total_events": total,
            "violation_rates": violation_rates
        }
