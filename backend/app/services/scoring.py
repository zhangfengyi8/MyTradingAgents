from __future__ import annotations

from typing import Tuple


RATING_TO_SCORE = {
    "BUY": 90,
    "OVERWEIGHT": 78,
    "HOLD": 58,
    "UNDERWEIGHT": 35,
    "SELL": 15,
}


def normalize_rating(raw_rating: str) -> str:
    rating = (raw_rating or "").strip().upper()
    if rating in RATING_TO_SCORE:
        return rating
    for candidate in RATING_TO_SCORE:
        if candidate in rating:
            return candidate
    return "HOLD"


def infer_confidence(score: int, risk_level: str) -> float:
    base = min(max(score / 100, 0.25), 0.95)
    if risk_level == "high":
        return round(max(base - 0.18, 0.2), 2)
    if risk_level == "low":
        return round(min(base + 0.08, 0.96), 2)
    return round(base, 2)


def infer_risk_level(score: int, reason: str) -> str:
    lowered = reason.lower()
    if any(keyword in lowered for keyword in ("volatile", "drawdown", "uncertain", "controversy")):
        return "high"
    if score >= 78:
        return "medium"
    if score >= 58:
        return "medium"
    return "high"


def score_rating(raw_rating: str, reason: str) -> Tuple[str, int, str, float]:
    rating = normalize_rating(raw_rating)
    score = RATING_TO_SCORE[rating]
    risk_level = infer_risk_level(score, reason)
    confidence = infer_confidence(score, risk_level)
    return rating, score, risk_level, confidence

