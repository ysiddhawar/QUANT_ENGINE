# discipline/override_logger.py

from datetime import datetime, timezone
from typing import Dict, Any, List
import uuid


class OverrideLogger:
    """
    Institutional Override Tracking Engine.

    Purpose:
    - Logs any manual intervention against automated rules
    - Captures:
        • Stop modification
        • Target modification
        • Manual exits
        • Size overrides
        • Risk parameter changes
        • Strategy bypass
    - Works for:
        • Retail discipline enforcement
        • Quant/HFT override audit trail
    - Generates structured override events
    """

    def __init__(self):
        self.override_log: List[Dict[str, Any]] = []

    # -----------------------------------------------------
    # Log override event
    # -----------------------------------------------------
    def log_override(
        self,
        trade_id: str,
        override_type: str,
        original_value: Any,
        new_value: Any,
        reason: str = None
    ) -> Dict[str, Any]:

        event = {
            "override_id": str(uuid.uuid4()),
            "trade_id": trade_id,
            "override_type": override_type,
            "original_value": original_value,
            "new_value": new_value,
            "delta": self._compute_delta(original_value, new_value),
            "reason": reason,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        self.override_log.append(event)

        return event

    # -----------------------------------------------------
    # Delta calculation (adaptive numeric diff)
    # -----------------------------------------------------
    def _compute_delta(self, original, new):

        try:
            return float(new) - float(original)
        except Exception:
            return None

    # -----------------------------------------------------
    # Retrieve log
    # -----------------------------------------------------
    def get_log(self) -> List[Dict[str, Any]]:
        return self.override_log

    # -----------------------------------------------------
    # Clear log (optional maintenance)
    # -----------------------------------------------------
    def clear_log(self):
        self.override_log = []
