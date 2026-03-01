import numpy as np
from collections import defaultdict
from core.execution_engine import ExecutionEngine
from core.registry import registry


class StrategyEvaluator:
    """
    Institutional Research Evaluation Layer

    - Portfolio-level execution
    - Per-strategy execution
    - Context-driven execution
    - Deterministic metric execution
    - Supports dependency graph via ExecutionEngine
    """

    def __init__(self, trades, use_net=True, fail_fast=False):

        self.trades = trades
        self.use_net = use_net
        self.engine = ExecutionEngine(fail_fast=fail_fast)

    # -----------------------------------------------------
    # Data Extraction
    # -----------------------------------------------------

    def _extract_returns(self, trades_subset):

        key = "net_pnl" if self.use_net else "gross_pnl"

        return np.array(
            [t[key] for t in trades_subset if key in t],
            dtype=np.float64
        )

    def _group_by_strategy(self):

        grouped = defaultdict(list)

        for trade in self.trades:
            grouped[trade["strategy"]].append(trade)

        return grouped

    # -----------------------------------------------------
    # Portfolio Evaluation
    # -----------------------------------------------------

    def evaluate_portfolio(self, category=None):

        returns = self._extract_returns(self.trades)

        if returns.size == 0:
            return {}

        context = self.engine.run(
            data={"returns": returns},
            category=category,
            registry=registry
        )

        return context.all_results()

    # -----------------------------------------------------
    # Per Strategy Evaluation
    # -----------------------------------------------------

    def evaluate_strategies(self, category=None):

        grouped = self._group_by_strategy()
        results = {}

        for strategy_name, trades_subset in grouped.items():

            returns = self._extract_returns(trades_subset)

            if returns.size == 0:
                continue

            context = self.engine.run(
                data={"returns": returns},
                category=category,
                registry=registry
            )

            results[strategy_name] = context.all_results()

        return results

    # -----------------------------------------------------
    # Full Evaluation
    # -----------------------------------------------------

    def full_evaluation(self, category=None):

        return {
            "portfolio": self.evaluate_portfolio(category),
            "strategies": self.evaluate_strategies(category)
        }
