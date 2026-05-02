from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date
from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel, Field


ProgressCallback = Callable[[str, int, str], None]


@dataclass
class AnalysisRequest:
    investment_amount: float
    analysis_date: str
    risk_profile: str = "balanced"
    investment_horizon: str = "mid_term"
    max_candidates: int = 5


@dataclass
class CandidateAnalysis:
    ticker: str
    company_name: str
    sector: str
    rating: str
    score: int
    confidence: float
    risk_level: str
    reason: str
    raw_signal: str
    debate_summary: Optional[str] = None
    data_points: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PortfolioPosition:
    ticker: str
    company_name: str
    sector: str
    weight: float
    amount: float
    shares_hint: Optional[int]
    rating: str
    confidence: float
    risk_level: str
    reason: str


@dataclass
class AnalysisResponse:
    analysis_date: str
    investment_amount: float
    risk_profile: str
    investment_horizon: str
    market_summary: str
    recommended_portfolio: List[PortfolioPosition]
    cash_ratio: float
    cash_amount: float
    buying_instructions: List[str]
    risk_disclaimer: str
    status: str = "completed"
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class AnalysisRunPayload(BaseModel):
    investment_amount: float = Field(..., gt=0, description="User investment amount")
    analysis_date: str = Field(default_factory=lambda: date.today().isoformat(), description="Analysis date in YYYY-MM-DD")
    risk_profile: str = Field(default="balanced")
    investment_horizon: str = Field(default="mid_term")
    max_candidates: int = Field(default=5, ge=1, le=10)

    def to_request(self) -> AnalysisRequest:
        return AnalysisRequest(
            investment_amount=self.investment_amount,
            analysis_date=self.analysis_date,
            risk_profile=self.risk_profile,
            investment_horizon=self.investment_horizon,
            max_candidates=self.max_candidates,
        )


class SyncAnalysisResponse(BaseModel):
    mode: str = "sync"
    result: Dict[str, Any]


class AnalysisTaskAccepted(BaseModel):
    task_id: int
    status: str
    stage: str
    progress: int
    status_message: Optional[str] = None


class AnalysisTaskStatus(BaseModel):
    task_id: int
    status: str
    stage: str
    progress: int
    status_message: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None


def today_request(investment_amount: float, analysis_date: Optional[str] = None) -> AnalysisRequest:
    return AnalysisRequest(
        investment_amount=investment_amount,
        analysis_date=analysis_date or date.today().isoformat(),
    )
