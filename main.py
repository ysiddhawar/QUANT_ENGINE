import numpy as np
from load_metrics import load_all
from core.execution_engine import ExecutionEngine
from core.registry import registry


load_all()

np.random.seed(42)

# ------------------------------------------------
# PERFORMANCE TEST
# ------------------------------------------------
sample_returns = np.random.normal(
    loc=0.001,
    scale=0.02,
    size=2000
)

data = {"returns": sample_returns}

try:
    registry.validate()
    print("✅ Registry Dependency Graph VALID\n")
except Exception as e:
    print("❌ Registry Validation Failed")
    print(e)
    exit()

engine = ExecutionEngine(fail_fast=False)

context = engine.run(
    data=data,
    category="performance",
    registry=registry
)

# ------------------------------------------------
# JOURNAL TEST
# ------------------------------------------------
print("\n--- JOURNAL COST → NET TEST ---\n")

journal_context = engine.run(
    data={
        "gross_pnl": sample_returns,
        "brokerage": np.zeros(len(sample_returns)),
        "slippage": np.zeros(len(sample_returns)),
        "swaps": np.zeros(len(sample_returns))
    },
    category="journal",
    registry=registry
)

# ------------------------------------------------
# PORTFOLIO TEST
# ------------------------------------------------
print("\n--- PORTFOLIO DAG TEST ---\n")

T = 1000
strategy_names = ["alpha", "beta", "gamma"]

returns_matrix = np.vstack([
    np.random.normal(0.001, 0.02, T),
    np.random.normal(0.0008, 0.018, T),
    np.random.normal(0.0012, 0.022, T)
])

spread_matrix = np.abs(
    np.random.normal(
        loc=0.0001,
        scale=0.00005,
        size=(len(strategy_names), T)
    )
)

portfolio_data = {
    "strategies": {
        name: returns_matrix[i]
        for i, name in enumerate(strategy_names)
    }
}

portfolio_context = engine.run(
    data=portfolio_data,
    category="portfolio",
    registry=registry
)

# ------------------------------------------------
# CAPITAL TEST
# ------------------------------------------------
print("\n--- CAPITAL DAG TEST ---\n")

capital_data = {
    "strategies": portfolio_data["strategies"],
    "spread_matrix": spread_matrix,
    "capital": 1_000_000,
    "total_capital": 1_000_000,
    "fractional_kelly": 0.5,
    "risk_per_trade": 0.01,
    "entry_price": 100,
    "stop_price": 98,
    "target_volatility": 0.15
}

capital_context = engine.run(
    data=capital_data,
    category="capital",
    registry=registry,
    parent=portfolio_context
)

# ------------------------------------------------
# 🔥 STRESS TEST
# ------------------------------------------------
stress_context = engine.run(
    data=capital_data,
    category="stress",
    registry=registry,
    parent=portfolio_context
)

print("\nStress Metrics:")
print(stress_context.get_result("stress_engine"))
print(stress_context.get_errors())

# ------------------------------------------------
# 🔥 SURVIVAL TEST
# ------------------------------------------------
survival_context = engine.run(
    data=capital_data,
    category="survival",
    registry=registry,
    parent=stress_context
)

print("\nSurvival Metrics:")
for key in (
    "fragility_score",
    "deployable_leverage",
    "kill_switch_threshold",
    "capital_throttle_policy",
    "drawdown_percentile",
    "capital_decay",
    "risk_of_ruin",
    "ruin_probability_mc",
    "survival_score",
    "survival_engine"
):
    print(f"{key}:", survival_context.get_result(key))
print(survival_context.get_errors())

# ------------------------------------------------
# 🔥 RISK CONTROL TEST
# ------------------------------------------------
risk_context = engine.run(
    data=capital_data,
    category="risk_control",
    registry=registry,
    parent=survival_context
)

print("\nRisk Control Metrics:")
for key in (
    "dynamic_throttle",
    "capital_throttle_engine",
    "kill_switch"
):
    print(f"{key}:", risk_context.get_result(key))
print(risk_context.get_errors())

# ------------------------------------------------
# CAPITAL METRICS
# ------------------------------------------------
print("\nCapital key metrics:")
for key in (
    "risk_budgeting",
    "kelly",
    "portfolio_position_sizer",
    "capital_engine",
    "position_sizer"
):
    print(f"{key}:", capital_context.get_result(key))
print(capital_context.get_errors())

# ------------------------------------------------
# PORTFOLIO METRICS
# ------------------------------------------------
print("\nPortfolio key metrics:")
for key in (
    "covariance_matrix",
    "risk_parity",
    "hierarchical_risk_parity",
    "drawdown_aware_capital_allocator",
    "dynamic_cluster_risk_budgeting",
):
    print(f"{key}:", portfolio_context.get_result(key))
print(portfolio_context.get_errors())

# ------------------------------------------------
# JOURNAL METRICS
# ------------------------------------------------
print("\nJournal key metrics:")
print("cost_summary:", journal_context.get_result("cost_summary"))
adj = journal_context.get_result("adjusted_pnl") or {}
adj_summary = {
    "total_gross_pnl": adj.get("total_gross_pnl"),
    "total_net_pnl": adj.get("total_net_pnl"),
    "cost_impact_ratio": adj.get("cost_impact_ratio"),
    "curve_points": len(adj.get("cumulative_net_curve", [])),
}
print("adjusted_pnl:", adj_summary)
print("trade_count:", journal_context.get_result("trade_count"))
print(journal_context.get_errors())

# ------------------------------------------------
# RESULTS
# ------------------------------------------------
print("\nExecution Metadata:\n")
print(context.metadata())

print("\nErrors (if any):\n")
print(context.get_errors())

# ------------------------------------------------
# CATEGORY COVERAGE REPORT
# ------------------------------------------------
print("\n--- CATEGORY COVERAGE REPORT ---\n")

coverage_contexts = {
    "performance": context,
    "journal": journal_context,
    "portfolio": portfolio_context,
    "capital": capital_context,
    "risk_control": risk_context,
    "stress": stress_context,
    "survival": survival_context,
}

default_data_by_category = {
    "performance": data,
    "journal": {
        "gross_pnl": sample_returns,
        "brokerage": np.zeros(len(sample_returns)),
        "slippage": np.zeros(len(sample_returns)),
        "swaps": np.zeros(len(sample_returns)),
    },
    "portfolio": portfolio_data,
    "capital": capital_data,
    "risk_control": capital_data,
    "stress": capital_data,
    "survival": capital_data,
    "robustness": data,
    "risk": data,
    "distributions": data,
    "regimes": data,
}

parent_by_category = {
    "capital": portfolio_context,
    "risk_control": portfolio_context,
    "stress": portfolio_context,
    "survival": portfolio_context,
}

all_categories = sorted(registry._categories.keys())

for cat in all_categories:
    metrics = registry.get_category_metrics(cat)
    ctx = coverage_contexts.get(cat)

    if ctx is None:
        run_data = default_data_by_category.get(cat, data)
        ctx = engine.run(
            data=run_data,
            category=cat,
            registry=registry,
            parent=parent_by_category.get(cat)
        )

    results = ctx.all_results()
    errors = ctx.get_errors()

    total = len(metrics)
    non_none = sum(results.get(m) is not None for m in metrics)
    none_list = [m for m in metrics if results.get(m) is None]

    print(f"[{cat}] total={total} non_none={non_none} none={total - non_none} errors={len(errors)}")
    if none_list:
        print("  none_metrics:", ", ".join(none_list))
    if errors:
        print("  error_metrics:", ", ".join(sorted(errors.keys())))
