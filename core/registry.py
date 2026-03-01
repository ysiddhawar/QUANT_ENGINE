from collections import defaultdict


class Registry:

    def __init__(self):
        self._metrics = {}
        self._dependencies = defaultdict(list)
        self._categories = defaultdict(list)

    # ----------------------------------------
    # REGISTER METRIC
    # ----------------------------------------

    def register(
        self,
        name,
        func,
        category=None,
        dependencies=None
    ):
        if name in self._metrics:
            raise ValueError(f"[Registry Error] Metric '{name}' already registered")

        self._metrics[name] = func

        if category:
            self._categories[category].append(name)

        self._dependencies[name] = dependencies or []

    # ----------------------------------------
    # ACCESSORS
    # ----------------------------------------

    def get_metric(self, name):
        return self._metrics.get(name)

    def get(self, name):
        return self.get_metric(name)

    def get_dependencies(self, name):
        return self._dependencies.get(name, [])

    def list_metrics(self):
        return list(self._metrics.keys())

    def get_category_metrics(self, category):
        return self._categories.get(category, [])

    # ----------------------------------------
    # DAG VALIDATION
    # ----------------------------------------

    def validate(self):

        for metric, deps in self._dependencies.items():
            for dep in deps:
                if dep not in self._metrics:
                    raise RuntimeError(
                        f"[Dependency Error]\n"
                        f"Metric '{metric}' depends on '{dep}'\n"
                        f"But '{dep}' is not registered."
                    )

        visited = set()
        stack = set()

        def visit(node):

            if node in stack:
                raise RuntimeError(
                    f"[Cycle Error]\n"
                    f"Circular dependency detected at '{node}'"
                )

            if node in visited:
                return

            stack.add(node)

            for dep in self._dependencies.get(node, []):
                visit(dep)

            stack.remove(node)
            visited.add(node)

        for metric in self._metrics:
            visit(metric)

    # ----------------------------------------
    # EXECUTION ORDER (TOPO SORT)
    # ----------------------------------------

    def execution_order(self):

        self.validate()

        visited = set()
        order = []

        def dfs(node):
            if node in visited:
                return
            visited.add(node)
            for dep in self._dependencies[node]:
                dfs(dep)
            order.append(node)

        for metric in self._metrics:
            dfs(metric)

        return order[::-1]


registry = Registry()


