from __future__ import annotations

from typing import Iterable, List

from app.core.config import (
    DEFAULT_CASH_RESERVE_RATIO,
    DEFAULT_MAX_POSITION_RATIO,
    DEFAULT_MIN_CANDIDATES,
)
from app.schemas.analysis import CandidateAnalysis, PortfolioPosition


def _candidate_weight(score: int, confidence: float, risk_level: str) -> float:
    risk_penalty = 0.65 if risk_level == "high" else 1.0
    return max(score * confidence * risk_penalty, 1.0)


def allocate_portfolio(
    candidates: Iterable[CandidateAnalysis],
    investment_amount: float,
    cash_ratio: float = DEFAULT_CASH_RESERVE_RATIO,
    max_position_ratio: float = DEFAULT_MAX_POSITION_RATIO,
) -> List[PortfolioPosition]:
    ranked = list(candidates)
    if not ranked:
        return []

    usable_capital = investment_amount * (1 - cash_ratio)
    raw_weights = [_candidate_weight(item.score, item.confidence, item.risk_level) for item in ranked]
    total_weight = sum(raw_weights)
    provisional_weights = [weight / total_weight for weight in raw_weights]

    capped_weights = [min(weight, max_position_ratio) for weight in provisional_weights]
    capped_total = sum(capped_weights)
    normalized_weights = [weight / capped_total for weight in capped_weights]

    positions: List[PortfolioPosition] = []
    for item, weight in zip(ranked, normalized_weights):
        amount = round(usable_capital * weight, 2)
        positions.append(
            PortfolioPosition(
                ticker=item.ticker,
                company_name=item.company_name,
                sector=item.sector,
                weight=round(weight, 4),
                amount=amount,
                shares_hint=None,
                rating=item.rating,
                confidence=item.confidence,
                risk_level=item.risk_level,
                reason=item.reason,
            )
        )

    if len(positions) < DEFAULT_MIN_CANDIDATES:
        return positions

    return positions

