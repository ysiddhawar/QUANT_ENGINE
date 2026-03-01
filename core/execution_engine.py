import time
from core.context import ExecutionContext


class ExecutionEngine:
    """
    Institutional Research Execution Engine

    - Runtime DAG resolution
    - Dependency-safe execution
    - Deterministic metric ordering
    - Execution profiling
    - Fail-fast or tolerant mode
    """

    def __init__(self, fail_fast=False):
        self.fail_fast = fail_fast

    # -----------------------------------------------------
    # Dependency Resolution with Cycle Detection
    # -----------------------------------------------------

    def _resolve_order(self, metrics, registry):

        resolved = []
        visiting = set()
        visited = set()

        def visit(metric):

            if metric in visited:
                return

            if metric in visiting:
                raise RuntimeError(
                    f"Circular dependency detected: {metric}"
                )

            visiting.add(metric)

            for dep in registry.get_dependencies(metric):
                visit(dep)

            visiting.remove(metric)
            visited.add(metric)
            resolved.append(metric)

        for m in metrics:
            visit(m)

        return resolved

    # -----------------------------------------------------
    # Execution
    # -----------------------------------------------------

    def run(self, data: dict, category=None, registry=None, parent=None):

        if registry is None:
            raise RuntimeError(
                "Registry not provided to ExecutionEngine"
            )

        context = ExecutionContext(data)

        # 🔥 Inherit upstream research state
        if parent is not None:
            context._cache = parent._cache

        # ---------------------------------------------
        # Metric Selection (SAFE)
        # ---------------------------------------------

        if category:
            metrics = registry.get_category_metrics(category)
        else:
            metrics = registry.list_metrics()

        # ---------------------------------------------
        # Dependency-safe ordering
        # ---------------------------------------------

        ordered = self._resolve_order(metrics, registry)

        # ---------------------------------------------
        # Execute Metrics
        # ---------------------------------------------

        for name in ordered:

            func = registry.get(name)

            if func is None:
                continue

            start = time.perf_counter()

            try:
                result = func(context)
                context.set_result(name, result)

            except Exception as e:

                context.set_error(name, e)

                if self.fail_fast:
                    raise e

                context.set_result(name, None)

            finally:
                context.set_cache(
                    f"{name}_exec_time",
                    time.perf_counter() - start
                )

        context.finalize()
        return context