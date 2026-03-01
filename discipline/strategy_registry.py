# discipline/strategy_registry.py

import json
import os
from typing import Dict, Any


class StrategyRegistry:
    """
    JSON-driven strategy registry.

    Purpose:
    - Stores strategy definitions
    - Stores checklist criteria
    - Stores risk rules
    - Stores regime constraints
    - Supports both retail checklist mode and quant automated mode
    - Fully scalable configuration layer

    Expected JSON structure per strategy:

    {
        "MeanReversion_v1": {
            "checklist": [
                "Price near VWAP",
                "RSI < 30",
                "Volume spike"
            ],
            "risk_rules": {
                "max_risk_per_trade": 0.01,
                "max_position_size": 0.05,
                "max_leverage": 3
            },
            "regime_filter": {
                "allowed_regimes": ["LOW", "MEDIUM"]
            },
            "execution_constraints": {
                "max_slippage_pct": 0.002,
                "max_spread_pct": 0.001
            }
        }
    }
    """

    def __init__(self, config_path: str):
        self.config_path = config_path
        self._strategies: Dict[str, Any] = {}
        self._load()

    # ----------------------------------------
    # Load JSON configuration
    # ----------------------------------------
    def _load(self):
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Strategy config not found: {self.config_path}")

        with open(self.config_path, "r") as f:
            self._strategies = json.load(f)

    # ----------------------------------------
    # Reload strategies dynamically
    # ----------------------------------------
    def reload(self):
        self._load()

    # ----------------------------------------
    # List available strategies
    # ----------------------------------------
    def list_strategies(self):
        return list(self._strategies.keys())

    # ----------------------------------------
    # Get full strategy config
    # ----------------------------------------
    def get_strategy(self, name: str) -> Dict[str, Any]:
        return self._strategies.get(name, {})

    # ----------------------------------------
    # Retrieve checklist items
    # ----------------------------------------
    def get_checklist(self, name: str):
        strategy = self.get_strategy(name)
        return strategy.get("checklist", [])

    # ----------------------------------------
    # Retrieve risk rules
    # ----------------------------------------
    def get_risk_rules(self, name: str):
        strategy = self.get_strategy(name)
        return strategy.get("risk_rules", {})

    # ----------------------------------------
    # Retrieve regime filter
    # ----------------------------------------
    def get_regime_filter(self, name: str):
        strategy = self.get_strategy(name)
        return strategy.get("regime_filter", {})

    # ----------------------------------------
    # Retrieve execution constraints
    # ----------------------------------------
    def get_execution_constraints(self, name: str):
        strategy = self.get_strategy(name)
        return strategy.get("execution_constraints", {})
