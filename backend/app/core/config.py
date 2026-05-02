from __future__ import annotations

from pathlib import Path


CORE_DIR = Path(__file__).resolve().parent
BACKEND_APP_DIR = CORE_DIR.parent
BACKEND_DIR = BACKEND_APP_DIR.parent
ROOT_DIR = BACKEND_DIR.parent
DATA_DIR = CORE_DIR / "data"

DEFAULT_STOCK_UNIVERSE_PATH = DATA_DIR / "default_stock_universe.json"

DEFAULT_RISK_PROFILE = "balanced"
DEFAULT_INVESTMENT_HORIZON = "mid_term"
DEFAULT_CASH_RESERVE_RATIO = 0.10
DEFAULT_MAX_POSITION_RATIO = 0.40
DEFAULT_MIN_CANDIDATES = 3
DEFAULT_MAX_CANDIDATES = 5
