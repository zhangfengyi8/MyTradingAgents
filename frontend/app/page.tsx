"use client";

import Link from "next/link";
import { FormEvent, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";

import type { AnalysisHistoryEntry } from "../services/analysisHistory";
import { listAnalysisHistory } from "../services/analysisHistory";

const Page = () => {
  const router = useRouter();
  const [amount, setAmount] = useState("10000");
  const [date, setDate] = useState("2026-04-05");
  const [history, setHistory] = useState<AnalysisHistoryEntry[]>([]);

  useEffect(() => {
    setHistory(listAnalysisHistory());
  }, []);

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const params = new URLSearchParams({
      amount,
      date,
      risk: "balanced",
      horizon: "mid_term",
    });
    router.push(`/progress?${params.toString()}`);
  };

  const historyItems = useMemo(() => history.slice(0, 8), [history]);

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 flex flex-col items-center gap-8 p-6">
      <section className="max-w-4xl text-center">
        <p className="text-sm uppercase tracking-[0.35em] text-cyan-300">AI 投研 · 资产配置</p>
        <h1 className="mt-4 text-4xl font-bold">一站式资产配置建议</h1>
        <p className="mt-3 text-slate-300">
          输入资金后，我们会自动整合宏观、新闻、技术与多 Agent 观点，快速生成可执行配置。
        </p>
      </section>

      <form onSubmit={handleSubmit} className="w-full max-w-xl rounded-3xl border border-slate-800 bg-slate-900/60 p-6 shadow-2xl shadow-cyan-900/10">
        <div className="grid gap-4">
          <label className="grid gap-2 text-sm text-slate-300">
            可投资金额
            <input
              value={amount}
              onChange={(event) => setAmount(event.target.value)}
              className="rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 text-base text-slate-100 outline-none"
              inputMode="decimal"
            />
          </label>
          <label className="grid gap-2 text-sm text-slate-300">
            分析日期
            <input
              type="date"
              value={date}
              onChange={(event) => setDate(event.target.value)}
              className="rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 text-base text-slate-100 outline-none"
            />
          </label>
          <button
            type="submit"
            className="mt-2 rounded-2xl bg-cyan-400 px-4 py-3 text-base font-semibold text-slate-950 transition hover:bg-cyan-300"
          >
            开始分析
          </button>
        </div>
      </form>

      <section className="w-full max-w-3xl grid gap-4 md:grid-cols-3">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
          <p className="text-xs uppercase text-slate-400">Step 1</p>
          <p className="text-lg font-semibold">输入预算</p>
          <p className="text-slate-400">填写您希望投入的金额，无需投资经验。</p>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
          <p className="text-xs uppercase text-slate-400">Step 2</p>
          <p className="text-lg font-semibold">Agent 分析</p>
          <p className="text-slate-400">TradingAgents 多角色辩论后，输出候选股票池。</p>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
          <p className="text-xs uppercase text-slate-400">Step 3</p>
          <p className="text-lg font-semibold">结果 & 执行</p>
          <p className="text-slate-400">呈现金额级配置、现金预留与购买指令。</p>
        </div>
      </section>

      <section className="w-full max-w-5xl rounded-3xl border border-slate-800 bg-slate-900/60 p-6 shadow-2xl shadow-cyan-900/10">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-slate-500">History</p>
            <h2 className="mt-2 text-2xl font-semibold text-white">本地历史记录</h2>
          </div>
          <p className="text-sm text-slate-400">仅保存在当前浏览器，无需登录</p>
        </div>

        {historyItems.length ? (
          <div className="mt-6 grid gap-4">
            {historyItems.map((item) => {
              const href =
                item.status === "completed"
                  ? `/result?taskId=${item.taskId}`
                  : `/progress?taskId=${item.taskId}&amount=${item.investmentAmount}&date=${item.analysisDate}&risk=${item.riskProfile}&horizon=${item.investmentHorizon}`;

              return (
                <Link
                  key={item.taskId}
                  href={href}
                  className="rounded-2xl border border-slate-800 bg-slate-950/60 p-4 transition hover:border-cyan-400/40 hover:bg-slate-950"
                >
                  <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
                    <div className="space-y-1">
                      <p className="text-sm font-semibold text-white">任务 #{item.taskId}</p>
                      <p className="text-sm text-slate-300">
                        金额 {item.investmentAmount} · 日期 {item.analysisDate} · {item.riskProfile} / {item.investmentHorizon}
                      </p>
                      <p className="text-sm text-slate-400">{item.marketSummary ?? item.statusMessage ?? "等待分析结果"}</p>
                    </div>
                    <div className="text-sm text-slate-300 md:text-right">
                      <p>状态 {item.status}</p>
                      <p>进度 {item.progress}%</p>
                    </div>
                  </div>
                </Link>
              );
            })}
          </div>
        ) : (
          <div className="mt-6 rounded-2xl border border-dashed border-slate-800 bg-slate-950/40 p-6 text-sm text-slate-400">
            还没有本地历史任务。提交一次分析后，这里会自动记录，可继续查看进度或直接打开结果。
          </div>
        )}
      </section>
    </main>
  );
};

export default Page;
