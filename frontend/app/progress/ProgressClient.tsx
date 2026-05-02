"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";

import { createAnalysisTask, getAnalysisTask } from "../../services/analysisService";
import { recordAcceptedTask, updateHistoryFromTaskStatus } from "../../services/analysisHistory";

const STAGE_LABELS: Record<string, string> = {
  queued: "任务排队",
  market_scan: "扫描市场与股票池",
  multi_agent_debate: "多 Agent 观点汇总",
  portfolio_construction: "生成配置方案",
  finalizing: "整理结果说明",
  completed: "分析完成",
  failed: "分析失败",
};

const STAGE_ORDER = ["queued", "market_scan", "multi_agent_debate", "portfolio_construction", "finalizing", "completed"];

const ProgressClient = () => {
  const router = useRouter();
  const searchParams = useSearchParams();
  const amount = searchParams.get("amount") ?? "10000";
  const date = searchParams.get("date") ?? "2026-04-05";
  const risk = searchParams.get("risk") ?? "balanced";
  const horizon = searchParams.get("horizon") ?? "mid_term";
  const existingTaskId = searchParams.get("taskId");

  const [taskId, setTaskId] = useState<number | null>(null);
  const [status, setStatus] = useState("creating");
  const [stage, setStage] = useState("queued");
  const [progress, setProgress] = useState(2);
  const [statusMessage, setStatusMessage] = useState("正在创建分析任务");
  const [error, setError] = useState<string | null>(null);

  const payload = useMemo(
    () => ({
      investment_amount: Number(amount),
      analysis_date: date,
      risk_profile: risk,
      investment_horizon: horizon,
      max_candidates: 5,
    }),
    [amount, date, risk, horizon]
  );

  const stageItems = useMemo(() => {
    const currentIndex = STAGE_ORDER.indexOf(stage);
    return STAGE_ORDER.map((item, index) => ({
      key: item,
      label: STAGE_LABELS[item] ?? item,
      active: item === stage,
      done: currentIndex > -1 && index < currentIndex,
    }));
  }, [stage]);

  useEffect(() => {
    let cancelled = false;

    if (existingTaskId) {
      setTaskId(Number(existingTaskId));
      setStatus("pending");
      setStage("queued");
      setProgress(5);
      setStatusMessage("正在恢复历史任务");
      return () => {
        cancelled = true;
      };
    }

    createAnalysisTask(payload)
      .then((response) => {
        if (cancelled) return;
        setTaskId(response.task_id);
        setStatus(response.status);
        setStage(response.stage);
        setProgress(response.progress);
        setStatusMessage(response.status_message ?? "任务已创建");
        recordAcceptedTask(response.task_id, payload, response.status_message);
      })
      .catch((err: Error) => {
        if (cancelled) return;
        setError(err.message || "创建任务失败");
        setStatus("failed");
        setStage("failed");
        setStatusMessage("创建任务失败");
      });

    return () => {
      cancelled = true;
    };
  }, [existingTaskId, payload]);

  useEffect(() => {
    if (!taskId) return;

    const timer = window.setInterval(async () => {
      try {
        const task = await getAnalysisTask(taskId);
        setStatus(task.status);
        setStage(task.stage);
        setProgress(task.progress);
        setStatusMessage(task.status_message ?? "分析任务执行中");
        updateHistoryFromTaskStatus(taskId, task, {
          investmentAmount: Number(amount),
          analysisDate: date,
          riskProfile: risk,
          investmentHorizon: horizon,
        });

        if (task.status === "completed" && task.result) {
          window.clearInterval(timer);
          router.replace(`/result?taskId=${taskId}`);
        }

        if (task.status === "failed") {
          window.clearInterval(timer);
          setError(task.error_message || "分析任务失败");
        }
      } catch (err) {
        window.clearInterval(timer);
        setError(err instanceof Error ? err.message : "获取任务状态失败");
        setStatus("failed");
        setStage("failed");
        setStatusMessage("任务状态查询失败");
      }
    }, 1200);

    return () => window.clearInterval(timer);
  }, [amount, date, horizon, risk, router, taskId]);

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 px-6 py-10">
      <section className="mx-auto max-w-4xl space-y-8">
        <header className="rounded-[2rem] border border-cyan-500/20 bg-[radial-gradient(circle_at_top,rgba(34,211,238,0.16),transparent_35%),linear-gradient(180deg,rgba(15,23,42,0.96),rgba(2,6,23,0.96))] p-8 shadow-[0_30px_80px_rgba(8,145,178,0.12)]">
          <p className="text-xs uppercase tracking-[0.5em] text-cyan-300">Analysis In Progress</p>
          <h1 className="mt-4 text-4xl font-bold text-white">正在分析中</h1>
          <p className="mt-3 text-base leading-8 text-slate-300">TradingAgents 正在整合宏观、新闻、技术、基本面与风险视角，生成可执行的资产配置结果。</p>

          <div className="mt-8 overflow-hidden rounded-full bg-slate-900/90">
            <div
              className="h-3 rounded-full bg-gradient-to-r from-cyan-400 via-sky-400 to-emerald-300 transition-all duration-700"
              style={{ width: `${Math.max(progress, 4)}%` }}
            />
          </div>

          <div className="mt-4 flex items-center justify-between text-sm text-slate-300">
            <span>{statusMessage}</span>
            <span>{progress}%</span>
          </div>
        </header>

        <section className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
          <div className="rounded-[2rem] border border-slate-800 bg-slate-900/70 p-6">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Stage Tracker</p>
                <h2 className="mt-2 text-2xl font-semibold text-white">任务阶段</h2>
              </div>
              <div className="rounded-full border border-slate-700 bg-slate-950/70 px-4 py-2 text-sm text-slate-300">
                当前阶段：{STAGE_LABELS[stage] ?? stage}
              </div>
            </div>

            <div className="mt-6 space-y-3">
              {stageItems.map((item) => (
                <div
                  key={item.key}
                  className={`rounded-2xl border p-4 transition ${
                    item.active
                      ? "border-cyan-400/40 bg-cyan-400/10"
                      : item.done
                        ? "border-emerald-400/30 bg-emerald-400/10"
                        : "border-slate-800 bg-slate-950/60"
                  }`}
                >
                  <div className="flex items-center justify-between gap-3">
                    <span className="text-sm font-medium text-slate-100">{item.label}</span>
                    <span className="text-xs uppercase tracking-[0.2em] text-slate-400">
                      {item.active ? "进行中" : item.done ? "已完成" : "等待中"}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="space-y-6">
            <section className="rounded-[2rem] border border-slate-800 bg-slate-900/70 p-6">
              <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Task Snapshot</p>
              <ul className="mt-4 space-y-3 text-sm text-slate-300">
                <li>任务编号：{taskId ?? "创建中"}</li>
                <li>任务状态：{status}</li>
                <li>输入金额：{amount}</li>
                <li>分析日期：{date}</li>
                <li>风险偏好：{risk}</li>
                <li>投资周期：{horizon}</li>
              </ul>
            </section>

            <section className="rounded-[2rem] border border-amber-400/20 bg-amber-500/8 p-6 text-sm leading-7 text-amber-100">
              当前阶段是产品演示版异步任务，结果仅供研究演示，非真实下单。
            </section>
          </div>
        </section>

        {error ? (
          <section className="rounded-[2rem] border border-rose-400/30 bg-rose-500/10 p-5 text-sm text-rose-200">
            {error}
          </section>
        ) : null}
      </section>
    </main>
  );
};

export default ProgressClient;
