"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";

import { getAnalysisTask, getDemoAnalysis } from "../../services/analysisService";
import { updateHistoryFromResult, updateHistoryFromTaskStatus } from "../../services/analysisHistory";
import type { AnalysisResponse, PortfolioPosition } from "../../services/types";

const SEGMENT_COLORS = ["#22d3ee", "#34d399", "#60a5fa", "#f59e0b", "#f472b6", "#a78bfa"];

function buildAllocationSegments(analysis: AnalysisResponse) {
  const positions = analysis.recommended_portfolio.map((position, index) => ({
    label: position.ticker,
    value: position.weight,
    color: SEGMENT_COLORS[index % SEGMENT_COLORS.length],
  }));

  return [
    ...positions,
    {
      label: "CASH",
      value: analysis.cash_ratio,
      color: "#1e293b",
    },
  ];
}

function buildPieStyle(analysis: AnalysisResponse) {
  const segments = buildAllocationSegments(analysis);
  let current = 0;
  const stops = segments.map((segment) => {
    const start = current * 100;
    current += segment.value;
    const end = current * 100;
    return `${segment.color} ${start.toFixed(2)}% ${end.toFixed(2)}%`;
  });

  return {
    background: `conic-gradient(${stops.join(", ")})`,
  };
}

function formatPercent(value: number) {
  return `${Math.round(value * 100)}%`;
}

function formatAmount(value: number) {
  return value.toLocaleString("zh-CN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

function getRiskTone(level: string) {
  switch (level.toLowerCase()) {
    case "low":
      return "bg-emerald-500/15 text-emerald-200 border-emerald-400/30";
    case "high":
      return "bg-rose-500/15 text-rose-200 border-rose-400/30";
    default:
      return "bg-cyan-500/15 text-cyan-200 border-cyan-400/30";
  }
}

function PositionCard({ position }: { position: PortfolioPosition }) {
  return (
    <article className="rounded-3xl border border-slate-800 bg-slate-900/70 p-5 shadow-[0_20px_60px_rgba(15,23,42,0.45)]">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-slate-500">{position.ticker}</p>
          <h3 className="mt-2 text-2xl font-semibold text-white">{position.company_name}</h3>
          <p className="mt-2 text-sm text-slate-400">{position.sector}</p>
        </div>
        <span className={`rounded-full border px-3 py-1 text-xs font-semibold uppercase ${getRiskTone(position.risk_level)}`}>
          {position.risk_level}
        </span>
      </div>

      <div className="mt-5 grid gap-3 sm:grid-cols-3">
        <div className="rounded-2xl bg-slate-950/70 p-4">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-500">配置比例</p>
          <p className="mt-2 text-2xl font-bold text-cyan-300">{formatPercent(position.weight)}</p>
        </div>
        <div className="rounded-2xl bg-slate-950/70 p-4">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-500">计划金额</p>
          <p className="mt-2 text-2xl font-bold text-emerald-300">{formatAmount(position.amount)}</p>
        </div>
        <div className="rounded-2xl bg-slate-950/70 p-4">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-500">信号强度</p>
          <p className="mt-2 text-2xl font-bold text-amber-300">{Math.round(position.confidence * 100)}</p>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2 text-xs text-slate-300">
        <span className="rounded-full border border-slate-700 px-3 py-1">评级 {position.rating}</span>
        {position.shares_hint ? <span className="rounded-full border border-slate-700 px-3 py-1">参考股数 {position.shares_hint}</span> : null}
      </div>

      <p className="mt-4 text-sm leading-7 text-slate-300">{position.reason}</p>
    </article>
  );
}

const ResultClient = () => {
  const searchParams = useSearchParams();
  const taskId = searchParams.get("taskId");

  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    const load = async () => {
      try {
        if (taskId) {
          const numericTaskId = Number(taskId);
          const task = await getAnalysisTask(numericTaskId);
          updateHistoryFromTaskStatus(numericTaskId, task);

          if (task.result) {
            updateHistoryFromResult(numericTaskId, task.result);
            if (!cancelled) setAnalysis(task.result);
            return;
          }
          if (task.error_message) {
            throw new Error(task.error_message);
          }
        }

        const demo = await getDemoAnalysis();
        if (!cancelled) setAnalysis(demo);
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "加载结果失败");
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    load();

    return () => {
      cancelled = true;
    };
  }, [taskId]);

  if (loading) {
    return (
      <main className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-100">
        <p className="animate-pulse text-lg">正在从 AI 生成配置...</p>
      </main>
    );
  }

  if (error) {
    return (
      <main className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-100">
        <p className="text-lg text-rose-300">{error}</p>
      </main>
    );
  }

  if (!analysis) {
    return (
      <main className="min-h-screen flex items-center justify-center bg-slate-950 text-slate-100">
        <p className="text-lg text-rose-300">无法获取分析结果，请稍后重试。</p>
      </main>
    );
  }

  const allocationSegments = buildAllocationSegments(analysis);
  const pieStyle = buildPieStyle(analysis);

  return (
    <main className="min-h-screen bg-slate-950 px-6 py-10 text-slate-100">
      <section className="mx-auto max-w-6xl space-y-8">
        <header className="rounded-[2rem] border border-cyan-500/20 bg-[radial-gradient(circle_at_top,rgba(34,211,238,0.18),transparent_35%),linear-gradient(180deg,rgba(15,23,42,0.96),rgba(2,6,23,0.96))] p-8 shadow-[0_30px_80px_rgba(8,145,178,0.12)]">
          <p className="text-xs uppercase tracking-[0.5em] text-cyan-300">AI Allocation Result</p>
          <div className="mt-4 grid gap-6 lg:grid-cols-[1.5fr_1fr] lg:items-end">
            <div>
              <h1 className="text-4xl font-semibold tracking-tight text-white">资产配置建议</h1>
              <p className="mt-4 max-w-3xl text-base leading-8 text-slate-300">{analysis.market_summary}</p>
            </div>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-1">
              <div className="rounded-3xl border border-slate-800 bg-slate-950/60 p-5">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">投资总额</p>
                <p className="mt-2 text-3xl font-bold text-emerald-300">{formatAmount(analysis.investment_amount)}</p>
              </div>
              <div className="rounded-3xl border border-slate-800 bg-slate-950/60 p-5">
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">风险档位</p>
                <p className="mt-2 text-3xl font-bold text-cyan-300">{analysis.risk_profile}</p>
              </div>
            </div>
          </div>
        </header>

        <section className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
          <div className="rounded-[2rem] border border-slate-800 bg-slate-900/65 p-6">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Allocation</p>
                <h2 className="mt-2 text-2xl font-semibold text-white">金额级配置饼图</h2>
              </div>
              <div className="text-right text-sm text-slate-400">
                <p>分析日期 {analysis.analysis_date}</p>
                <p>周期 {analysis.investment_horizon}</p>
              </div>
            </div>

            <div className="mt-8 grid gap-8 lg:grid-cols-[320px_1fr] lg:items-center">
              <div className="mx-auto flex h-72 w-72 items-center justify-center rounded-full border border-slate-700/80 p-5 shadow-[inset_0_0_80px_rgba(15,23,42,0.95)]" style={pieStyle}>
                <div className="flex h-36 w-36 flex-col items-center justify-center rounded-full border border-slate-800 bg-slate-950/95 text-center shadow-[0_10px_30px_rgba(2,6,23,0.8)]">
                  <span className="text-xs uppercase tracking-[0.3em] text-slate-500">Cash</span>
                  <span className="mt-2 text-3xl font-bold text-cyan-300">{formatPercent(analysis.cash_ratio)}</span>
                  <span className="mt-2 text-xs text-slate-400">{formatAmount(analysis.cash_amount)}</span>
                </div>
              </div>

              <div className="space-y-3">
                {allocationSegments.map((segment) => (
                  <div key={segment.label} className="rounded-2xl border border-slate-800 bg-slate-950/65 p-4">
                    <div className="flex items-center justify-between gap-3">
                      <div className="flex items-center gap-3">
                        <span className="h-3 w-3 rounded-full" style={{ backgroundColor: segment.color }} />
                        <span className="text-sm font-medium text-slate-200">{segment.label}</span>
                      </div>
                      <span className="text-sm font-semibold text-white">{formatPercent(segment.value)}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="space-y-6">
            <section className="rounded-[2rem] border border-slate-800 bg-slate-900/65 p-6">
              <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Execution</p>
              <h2 className="mt-2 text-2xl font-semibold text-white">买入指令</h2>
              <div className="mt-5 space-y-3">
                {analysis.buying_instructions.map((instruction) => (
                  <div key={instruction} className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4 text-sm leading-7 text-slate-300">
                    {instruction}
                  </div>
                ))}
              </div>
            </section>

            <section className="rounded-[2rem] border border-amber-400/25 bg-amber-500/8 p-6">
              <p className="text-xs uppercase tracking-[0.3em] text-amber-200/70">Risk Note</p>
              <p className="mt-3 text-sm leading-7 text-amber-100">{analysis.risk_disclaimer}</p>
              {analysis.warnings.length ? (
                <div className="mt-4 space-y-2">
                  {analysis.warnings.map((warning) => (
                    <p key={warning} className="rounded-2xl border border-amber-300/20 bg-slate-950/20 px-4 py-3 text-sm text-amber-100/90">
                      {warning}
                    </p>
                  ))}
                </div>
              ) : null}
            </section>
          </div>
        </section>

        <section className="space-y-4">
          <div className="flex items-end justify-between gap-4">
            <div>
              <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Positions</p>
              <h2 className="mt-2 text-2xl font-semibold text-white">候选标的与仓位说明</h2>
            </div>
            <p className="text-sm text-slate-400">共 {analysis.recommended_portfolio.length} 只候选股票</p>
          </div>

          <div className="grid gap-4 xl:grid-cols-2">
            {analysis.recommended_portfolio.map((position) => (
              <PositionCard key={position.ticker} position={position} />
            ))}
          </div>
        </section>
      </section>
    </main>
  );
};

export default ResultClient;
