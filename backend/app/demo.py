from __future__ import annotations

import argparse
import json

from app.schemas.analysis import AnalysisRequest
from app.services.portfolio_analysis import PortfolioAnalysisService


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the backend portfolio analysis demo.")
    parser.add_argument("--amount", type=float, default=10000, help="Investment amount")
    parser.add_argument("--date", type=str, default="2026-04-05", help="Analysis date in YYYY-MM-DD")
    parser.add_argument("--risk", type=str, default="balanced", help="Risk profile")
    parser.add_argument("--horizon", type=str, default="mid_term", help="Investment horizon")
    parser.add_argument("--max-candidates", type=int, default=5, help="Maximum number of candidates")
    args = parser.parse_args()

    service = PortfolioAnalysisService()
    result = service.run(
        AnalysisRequest(
            investment_amount=args.amount,
            analysis_date=args.date,
            risk_profile=args.risk,
            investment_horizon=args.horizon,
            max_candidates=args.max_candidates,
        )
    )
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

