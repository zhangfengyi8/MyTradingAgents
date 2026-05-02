from __future__ import annotations

from typing import List, Optional, Set

from app.core.config import (
    DEFAULT_CASH_RESERVE_RATIO,
    DEFAULT_MAX_CANDIDATES,
    DEFAULT_MIN_CANDIDATES,
)
from app.schemas.analysis import AnalysisRequest, AnalysisResponse, CandidateAnalysis, ProgressCallback
from app.services.allocator import allocate_portfolio
from app.services.engine import AnalysisEngine, TradingAgentsSetupError, create_default_engine
from app.services.universe import StockUniverseItem, load_stock_universe


RISK_DISCLAIMER = "本结果仅用于 AI 投研辅助与产品演示，不构成任何保证收益或持牌投资建议。"


class PortfolioAnalysisService:
    def __init__(
        self,
        engine: Optional[AnalysisEngine] = None,
        stock_universe: Optional[List[StockUniverseItem]] = None,
    ) -> None:
        self.engine = engine or create_default_engine()
        self.stock_universe = stock_universe or load_stock_universe()

    def run(self, request: AnalysisRequest, progress_callback: Optional[ProgressCallback] = None) -> AnalysisResponse:
        warnings: List[str] = []
        analyzed: List[CandidateAnalysis] = []

        self._report(progress_callback, "market_scan", 15, "正在扫描股票池与市场背景")
        total = len(self.stock_universe)

        for index, stock in enumerate(self.stock_universe, start=1):
            try:
                analyzed.append(self.engine.analyze(stock, request.analysis_date))
            except TradingAgentsSetupError as exc:
                warnings.append(f"{stock.ticker} analysis failed: {exc}")
            except Exception as exc:  # pragma: no cover
                warnings.append(f"{stock.ticker} analysis failed: {exc}")

            if total:
                progress = min(70, 15 + int(index / total * 55))
                self._report(
                    progress_callback,
                    "market_scan",
                    progress,
                    f"已完成 {index}/{total} 只候选标的的初步扫描",
                )

        self._report(progress_callback, "multi_agent_debate", 78, "正在汇总多 Agent 讨论结果")
        if not analyzed:
            raise TradingAgentsSetupError("所有候选标的都分析失败，无法生成真实配置结果。")
        top_candidates = self._select_candidates(analyzed, request.max_candidates)

        self._report(progress_callback, "portfolio_construction", 88, "正在生成资产配置方案")
        positions = allocate_portfolio(
            candidates=top_candidates,
            investment_amount=request.investment_amount,
            cash_ratio=DEFAULT_CASH_RESERVE_RATIO,
        )

        if len(positions) < DEFAULT_MIN_CANDIDATES:
            warnings.append("High-conviction candidates are limited; portfolio breadth is below the MVP target.")

        cash_amount = round(request.investment_amount * DEFAULT_CASH_RESERVE_RATIO, 2)
        market_summary = self._build_market_summary(top_candidates)
        buying_instructions = self._build_buying_instructions(positions, cash_amount)
        status = "degraded_completed" if warnings else "completed"

        self._report(progress_callback, "finalizing", 96, "正在整理结果说明与风险提示")

        return AnalysisResponse(
            analysis_date=request.analysis_date,
            investment_amount=request.investment_amount,
            risk_profile=request.risk_profile,
            investment_horizon=request.investment_horizon,
            market_summary=market_summary,
            recommended_portfolio=positions,
            cash_ratio=DEFAULT_CASH_RESERVE_RATIO,
            cash_amount=cash_amount,
            buying_instructions=buying_instructions,
            risk_disclaimer=RISK_DISCLAIMER,
            status=status,
            warnings=warnings,
        )

    def _select_candidates(
        self,
        analyzed: List[CandidateAnalysis],
        max_candidates: int = DEFAULT_MAX_CANDIDATES,
    ) -> List[CandidateAnalysis]:
        ranked = sorted(analyzed, key=lambda item: (item.score, item.confidence), reverse=True)

        selected: List[CandidateAnalysis] = []
        used_sectors: Set[str] = set()

        for item in ranked:
            if item.rating in {"SELL", "UNDERWEIGHT"}:
                continue
            if item.sector in used_sectors and len(selected) >= DEFAULT_MIN_CANDIDATES:
                continue
            selected.append(item)
            used_sectors.add(item.sector)
            if len(selected) >= max_candidates:
                break

        return selected

    def _build_market_summary(self, candidates: List[CandidateAnalysis]) -> str:
        if not candidates:
            return "本次未筛选出足够可信的候选标的，系统建议暂时观望并等待更清晰的市场信号。"

        top = candidates[0]
        sectors = ", ".join(sorted({item.sector for item in candidates}))
        return (
            f"本次组合优先关注 {sectors} 方向。当前最高优先级标的是 {top.company_name}（{top.ticker}），"
            f"综合信号评级为 {top.rating}，系统倾向采用分散配置而非单一重仓。"
        )

    def _build_buying_instructions(self, positions, cash_amount: float) -> List[str]:
        instructions = [
            f"优先关注 {position.company_name}（{position.ticker}），计划买入约 {position.amount:.2f}。"
            for position in positions
        ]
        instructions.append(f"建议保留约 {cash_amount:.2f} 现金，用于控制波动风险与后续补仓。")
        return instructions

    def _report(
        self,
        callback: Optional[ProgressCallback],
        stage: str,
        progress: int,
        message: str,
    ) -> None:
        if callback is not None:
            callback(stage, progress, message)
