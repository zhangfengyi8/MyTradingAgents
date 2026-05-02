from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List

from app.core.config import DEFAULT_STOCK_UNIVERSE_PATH


@dataclass(frozen=True)
class StockUniverseItem:
    ticker: str
    company_name: str
    sector: str


def load_stock_universe(path: Path = DEFAULT_STOCK_UNIVERSE_PATH) -> List[StockUniverseItem]:
    with path.open("r", encoding="utf-8") as file:
        raw_items = json.load(file)

    return [StockUniverseItem(**item) for item in raw_items]

