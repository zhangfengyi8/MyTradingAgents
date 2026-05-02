from __future__ import annotations

import os
import sys
from dataclasses import dataclass

try:
    from typing import Protocol
except ImportError:  # pragma: no cover
    from typing_extensions import Protocol

from app.core.settings import ROOT_DIR, TRADINGAGENTS_DIR, settings
from app.schemas.analysis import CandidateAnalysis
from app.services.scoring import score_rating
from app.services.universe import StockUniverseItem


class AnalysisEngine(Protocol):
    def analyze(self, stock: StockUniverseItem, analysis_date: str) -> CandidateAnalysis:
        """Analyze a single stock and return a normalized candidate result."""


class TradingAgentsSetupError(RuntimeError):
    """Raised when the live TradingAgents stack is not ready to run."""


@dataclass
class MockAnalysisEngine:
    """Fallback engine for local scaffolding when model keys are not configured."""

    def analyze(self, stock: StockUniverseItem, analysis_date: str) -> CandidateAnalysis:
        seed = sum(ord(char) for char in stock.ticker) % 4
        rating = ("BUY", "OVERWEIGHT", "HOLD", "UNDERWEIGHT")[seed]
        reason = (
            f"{stock.company_name} shows relatively stable large-cap characteristics, "
            f"and the MVP mock engine treats its recent signal as {rating.lower()} for {analysis_date}."
        )
        normalized_rating, score, risk_level, confidence = score_rating(rating, reason)
        return CandidateAnalysis(
            ticker=stock.ticker,
            company_name=stock.company_name,
            sector=stock.sector,
            rating=normalized_rating,
            score=score,
            confidence=confidence,
            risk_level=risk_level,
            reason=reason,
            raw_signal=rating,
            debate_summary="Mock analysis mode is active because no live model configuration was detected.",
        )


class TradingAgentsEngine:
    def __init__(self) -> None:
        self._ensure_source_path()
        self._export_provider_env()
        self._validate_runtime_requirements()

        try:
            from tradingagents.default_config import DEFAULT_CONFIG
            from tradingagents.graph.trading_graph import TradingAgentsGraph
        except Exception as exc:  # pragma: no cover
            raise TradingAgentsSetupError(
                "TradingAgents 源码或依赖无法导入，请先安装其依赖并确认本地源码完整。"
            ) from exc

        config = DEFAULT_CONFIG.copy()
        config["project_dir"] = str(TRADINGAGENTS_DIR / "tradingagents")
        config["results_dir"] = str(ROOT_DIR / "runtime" / "tradingagents_results")
        config["data_cache_dir"] = str(TRADINGAGENTS_DIR / "tradingagents" / "dataflows" / "data_cache")
        config["llm_provider"] = settings.tradingagents_llm_provider
        config["backend_url"] = settings.tradingagents_backend_url
        config["deep_think_llm"] = settings.tradingagents_deep_think_llm
        config["quick_think_llm"] = settings.tradingagents_quick_think_llm
        config["max_debate_rounds"] = settings.tradingagents_max_debate_rounds
        config["max_risk_discuss_rounds"] = settings.tradingagents_max_risk_discuss_rounds

        if settings.tradingagents_openai_reasoning_effort:
            config["openai_reasoning_effort"] = settings.tradingagents_openai_reasoning_effort
        if settings.tradingagents_google_thinking_level:
            config["google_thinking_level"] = settings.tradingagents_google_thinking_level
        if settings.tradingagents_anthropic_effort:
            config["anthropic_effort"] = settings.tradingagents_anthropic_effort

        self.graph = TradingAgentsGraph(
            debug=False,
            config=config,
            selected_analysts=settings.tradingagents_selected_analyst_list,
        )

    def analyze(self, stock: StockUniverseItem, analysis_date: str) -> CandidateAnalysis:
        try:
            final_state, decision = self.graph.propagate(stock.ticker, analysis_date)
        except Exception as exc:  # pragma: no cover
            raise TradingAgentsSetupError(
                f"TradingAgents 在分析 {stock.ticker} 时执行失败：{exc}"
            ) from exc

        reason = (
            final_state.get("final_trade_decision")
            or final_state.get("investment_plan")
            or final_state.get("trader_investment_plan")
            or ""
        )
        normalized_rating, score, risk_level, confidence = score_rating(decision, reason)
        return CandidateAnalysis(
            ticker=stock.ticker,
            company_name=stock.company_name,
            sector=stock.sector,
            rating=normalized_rating,
            score=score,
            confidence=confidence,
            risk_level=risk_level,
            reason=_compress_reason(reason),
            raw_signal=decision,
            debate_summary=final_state.get("investment_plan"),
            data_points={
                "engine_mode": "tradingagents",
                "market_report": final_state.get("market_report"),
                "sentiment_report": final_state.get("sentiment_report"),
                "news_report": final_state.get("news_report"),
                "fundamentals_report": final_state.get("fundamentals_report"),
                "investment_debate": final_state.get("investment_debate_state"),
                "risk_debate": final_state.get("risk_debate_state"),
                "trader_investment_plan": final_state.get("trader_investment_plan"),
                "investment_plan": final_state.get("investment_plan"),
                "final_trade_decision": final_state.get("final_trade_decision"),
            },
        )

    def _ensure_source_path(self) -> None:
        if not TRADINGAGENTS_DIR.exists():
            raise TradingAgentsSetupError(
                f"未找到本地 TradingAgents 源码目录：{TRADINGAGENTS_DIR}"
            )
        path_str = str(TRADINGAGENTS_DIR)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)

    def _export_provider_env(self) -> None:
        env_values = {
            "OPENAI_API_KEY": settings.openai_api_key,
            "DEEPSEEK_API_KEY": settings.deepseek_api_key,
            "ANTHROPIC_API_KEY": settings.anthropic_api_key,
            "GOOGLE_API_KEY": settings.google_api_key,
            "XAI_API_KEY": settings.xai_api_key,
            "OPENROUTER_API_KEY": settings.openrouter_api_key,
            "ALPHA_VANTAGE_API_KEY": settings.alpha_vantage_api_key,
        }
        for name, value in env_values.items():
            if value:
                os.environ[name] = value

    def _validate_runtime_requirements(self) -> None:
        provider = settings.tradingagents_llm_provider.lower()
        required_env_by_provider = {
            "openai": settings.openai_api_key,
            "deepseek": settings.deepseek_api_key or settings.openai_api_key,
            "google": settings.google_api_key,
            "anthropic": settings.anthropic_api_key,
            "xai": settings.xai_api_key,
            "openrouter": settings.openrouter_api_key,
        }
        required_value = required_env_by_provider.get(provider)
        required_name = {
            "openai": "OPENAI_API_KEY",
            "deepseek": "DEEPSEEK_API_KEY",
            "google": "GOOGLE_API_KEY",
            "anthropic": "ANTHROPIC_API_KEY",
            "xai": "XAI_API_KEY",
            "openrouter": "OPENROUTER_API_KEY",
        }.get(provider)
        if required_name and not required_value:
            raise TradingAgentsSetupError(
                f"已启用真实 TradingAgents 模式，但缺少必需环境变量：{required_name}"
            )


def create_default_engine() -> AnalysisEngine:
    mode = settings.analysis_engine_mode.lower()
    if mode == "mock":
        return MockAnalysisEngine()
    if mode == "tradingagents":
        return TradingAgentsEngine()
    if mode == "auto":
        provider = settings.tradingagents_llm_provider.lower()
        value_map = {
            "openai": settings.openai_api_key,
            "deepseek": settings.deepseek_api_key or settings.openai_api_key,
            "google": settings.google_api_key,
            "anthropic": settings.anthropic_api_key,
            "xai": settings.xai_api_key,
            "openrouter": settings.openrouter_api_key,
        }
        if value_map.get(provider):
            return TradingAgentsEngine()
        return MockAnalysisEngine()
    raise TradingAgentsSetupError(f"不支持的 ANALYSIS_ENGINE_MODE: {settings.analysis_engine_mode}")


def _compress_reason(text: str, max_length: int = 220) -> str:
    compact = " ".join(text.split())
    if len(compact) <= max_length:
        return compact
    return compact[: max_length - 3] + "..."
