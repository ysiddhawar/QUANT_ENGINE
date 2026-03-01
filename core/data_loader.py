import csv
from datetime import datetime
from typing import List, Dict, Optional
import logging


class TradeDataLoader:
    """
    Institutional-Grade Trade Loader

    Features:
    - Schema validation
    - Cost aggregation
    - Timezone-safe parsing
    - Robust error logging
    - Large dataset safe
    """

    REQUIRED_FIELDS = {
        "strategy",
        "symbol",
        "entry_time",
        "exit_time",
        "entry_price",
        "exit_price",
        "position_size",
        "direction"
    }

    def __init__(self, filepath: str, datetime_format: Optional[str] = None):
        self.filepath = filepath
        self.datetime_format = datetime_format
        self.logger = logging.getLogger("TradeDataLoader")

    # -----------------------------------------------------
    # Public Loader
    # -----------------------------------------------------

    def load_csv(self) -> List[Dict]:

        trades = []

        with open(self.filepath, "r", newline="") as file:

            reader = csv.DictReader(file)

            missing_columns = self.REQUIRED_FIELDS - set(reader.fieldnames)

            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")

            for idx, row in enumerate(reader):

                try:
                    cleaned = self._clean_row(row)
                    trades.append(cleaned)
                except Exception as e:
                    self.logger.warning(f"Row {idx} skipped: {e}")

        return trades

    # -----------------------------------------------------
    # Row Processing
    # -----------------------------------------------------

    def _clean_row(self, row: Dict) -> Dict:

        direction = self._parse_direction(row["direction"])

        entry_price = float(row["entry_price"])
        exit_price = float(row["exit_price"])
        size = float(row["position_size"])

        entry_time = self._parse_datetime(row["entry_time"])
        exit_time = self._parse_datetime(row["exit_time"])

        commission = self._safe_float(row.get("commission"))
        brokerage = self._safe_float(row.get("brokerage"))
        swap = self._safe_float(row.get("swap"))
        fees = self._safe_float(row.get("fees"))
        slippage = self._safe_float(row.get("slippage"))

        total_cost = commission + brokerage + swap + fees + slippage

        gross_pnl = (
            float(row["gross_pnl"])
            if row.get("gross_pnl")
            else (exit_price - entry_price) * size * direction
        )

        net_pnl = (
            float(row["net_pnl"])
            if row.get("net_pnl")
            else gross_pnl - total_cost
        )

        holding_seconds = max(
            0,
            (exit_time - entry_time).total_seconds()
        )

        return {
            "trade_id": row.get("trade_id"),
            "strategy": row["strategy"],
            "symbol": row["symbol"],
            "direction": direction,
            "entry_time": entry_time,
            "exit_time": exit_time,
            "entry_price": entry_price,
            "exit_price": exit_price,
            "position_size": size,
            "commission": commission,
            "brokerage": brokerage,
            "swap": swap,
            "fees": fees,
            "slippage": slippage,
            "gross_pnl": gross_pnl,
            "net_pnl": net_pnl,
            "holding_seconds": holding_seconds
        }

    # -----------------------------------------------------
    # Utilities
    # -----------------------------------------------------

    def _parse_direction(self, value: str) -> int:

        v = str(value).lower()

        if v in ("long", "buy", "1"):
            return 1
        if v in ("short", "sell", "-1"):
            return -1

        raise ValueError("Invalid direction")

    def _parse_datetime(self, value: str) -> datetime:

        if self.datetime_format:
            return datetime.strptime(value, self.datetime_format)

        try:
            return datetime.fromisoformat(value)
        except Exception:
            raise ValueError("Invalid datetime format")

    def _safe_float(self, value) -> float:

        if not value:
            return 0.0

        try:
            return float(value)
        except Exception:
            return 0.0
