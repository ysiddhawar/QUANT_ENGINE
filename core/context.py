import time
import uuid
from typing import Any, Dict


class ExecutionContext:
    """
    Institutional Research Execution Context

    Responsibilities:
    - Immutable input storage
    - Result container
    - Shared computation cache
    - Execution metadata tracking
    - Error logging per metric
    - Traceability (run_id)
    """

    __slots__ = (
        "_data",
        "_results",
        "_cache",
        "_errors",
        "_metadata"
    )

    def __init__(self, data: Dict[str, Any]):

        # Immutable reference (prevent accidental overwrite)
        self._data = data

        self._results: Dict[str, Any] = {}
        self._cache: Dict[str, Any] = {}
        self._errors: Dict[str, str] = {}

        self._metadata = {
            "run_id": str(uuid.uuid4()),
            "start_time": time.perf_counter(),
            "execution_time": None,
            "metric_count": 0
        }

    # ---------------------------------------------
    # Data Access (Read-only)
    # ---------------------------------------------

    @property
    def data(self) -> Dict[str, Any]:
        return self._data

    # ---------------------------------------------
    # Result Handling
    # ---------------------------------------------

    def set_result(self, name: str, value: Any):
        self._results[name] = value
        self._metadata["metric_count"] += 1

    def get_result(self, name: str):
        return self._results.get(name)

    def all_results(self):
        return self._results

    # ---------------------------------------------
    # Cache Handling
    # ---------------------------------------------

    def set_cache(self, key: str, value: Any):
        self._cache[key] = value

    def get_cache(self, key: str):
        return self._cache.get(key)

    # ---------------------------------------------
    # Error Tracking
    # ---------------------------------------------

    def set_error(self, name: str, error: Exception):
        self._errors[name] = str(error)

    def get_errors(self):
        return self._errors

    # ---------------------------------------------
    # Finalization
    # ---------------------------------------------

    def finalize(self):
        self._metadata["execution_time"] = (
            time.perf_counter() - self._metadata["start_time"]
        )

    def metadata(self):
        return self._metadata

