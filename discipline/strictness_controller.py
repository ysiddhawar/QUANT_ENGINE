# discipline/strictness_controller.py

from enum import Enum
from typing import Dict, Any


class StrictnessLevel(Enum):
    """
    Defines discipline enforcement mode.

    SOFT:
        - Allows trade
        - Logs violations
        - Retail default mode

    MEDIUM:
        - Warns before trade
        - Requires override confirmation

    STRICT:
        - Blocks trade if rules violated
        - Quant / HFT default mode
    """
    SOFT = "soft"
    MEDIUM = "medium"
    STRICT = "strict"


class StrictnessController:
    """
    Controls discipline enforcement intensity.

    Used by:
    - Retail checklist mode
    - Quant automated enforcement
    - Prop firm evaluation logic
    """

    def __init__(self, level: str = "soft"):
        self.level = StrictnessLevel(level)

    # ----------------------------------------
    # Evaluate pre-trade violations
    # ----------------------------------------
    def evaluate(self, violations: Dict[str, Any]) -> Dict[str, Any]:
        """
        violations format:
        {
            "risk_breach": True,
            "regime_blocked": False,
            "checklist_incomplete": True
        }
        """

        has_violation = any(violations.values())

        if not has_violation:
            return {
                "allow_trade": True,
                "action": "none"
            }

        # ------------------------------
        # Soft Mode
        # ------------------------------
        if self.level == StrictnessLevel.SOFT:
            return {
                "allow_trade": True,
                "action": "log_only"
            }

        # ------------------------------
        # Medium Mode
        # ------------------------------
        if self.level == StrictnessLevel.MEDIUM:
            return {
                "allow_trade": True,
                "action": "require_override_confirmation"
            }

        # ------------------------------
        # Strict Mode
        # ------------------------------
        if self.level == StrictnessLevel.STRICT:
            return {
                "allow_trade": False,
                "action": "block_trade"
            }

        # Fallback
        return {
            "allow_trade": True,
            "action": "none"
        }

    # ----------------------------------------
    # Update strictness dynamically
    # ----------------------------------------
    def set_level(self, level: str):
        self.level = StrictnessLevel(level)

    # ----------------------------------------
    # Retrieve current strictness
    # ----------------------------------------
    def get_level(self):
        return self.level.value
