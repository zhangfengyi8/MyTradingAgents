import type { AnalysisResponse, AnalysisTaskStatus } from "./types";
import type { RunAnalysisPayload } from "./analysisService";

const STORAGE_KEY = "mytradingagents.analysis.history";

export interface AnalysisHistoryEntry {
  taskId: number;
  investmentAmount: number;
  analysisDate: string;
  riskProfile: string;
  investmentHorizon: string;
  status: string;
  stage: string;
  progress: number;
  statusMessage?: string | null;
  errorMessage?: string | null;
  marketSummary?: string | null;
  createdAt: string;
  updatedAt: string;
}

function canUseStorage() {
  return typeof window !== "undefined" && typeof window.localStorage !== "undefined";
}

function readEntries(): AnalysisHistoryEntry[] {
  if (!canUseStorage()) {
    return [];
  }

  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) {
      return [];
    }
    const parsed = JSON.parse(raw) as AnalysisHistoryEntry[];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function writeEntries(entries: AnalysisHistoryEntry[]) {
  if (!canUseStorage()) {
    return;
  }
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(entries));
}

function sortEntries(entries: AnalysisHistoryEntry[]) {
  return [...entries].sort((left, right) => right.updatedAt.localeCompare(left.updatedAt));
}

export function listAnalysisHistory(): AnalysisHistoryEntry[] {
  return sortEntries(readEntries());
}

export function upsertAnalysisHistoryEntry(entry: AnalysisHistoryEntry) {
  const entries = readEntries().filter((item) => item.taskId !== entry.taskId);
  entries.push(entry);
  writeEntries(sortEntries(entries));
}

export function recordAcceptedTask(taskId: number, payload: RunAnalysisPayload, statusMessage?: string | null) {
  const now = new Date().toISOString();
  upsertAnalysisHistoryEntry({
    taskId,
    investmentAmount: payload.investment_amount,
    analysisDate: payload.analysis_date,
    riskProfile: payload.risk_profile ?? "balanced",
    investmentHorizon: payload.investment_horizon ?? "mid_term",
    status: "pending",
    stage: "queued",
    progress: 5,
    statusMessage: statusMessage ?? "任务已创建，等待后台执行",
    createdAt: now,
    updatedAt: now,
  });
}

export function updateHistoryFromTaskStatus(
  taskId: number,
  taskStatus: AnalysisTaskStatus,
  fallback?: Partial<Pick<AnalysisHistoryEntry, "investmentAmount" | "analysisDate" | "riskProfile" | "investmentHorizon" | "createdAt">>
) {
  const existing = readEntries().find((item) => item.taskId === taskId);
  const now = new Date().toISOString();

  upsertAnalysisHistoryEntry({
    taskId,
    investmentAmount: existing?.investmentAmount ?? fallback?.investmentAmount ?? 0,
    analysisDate: existing?.analysisDate ?? fallback?.analysisDate ?? "",
    riskProfile: existing?.riskProfile ?? fallback?.riskProfile ?? "balanced",
    investmentHorizon: existing?.investmentHorizon ?? fallback?.investmentHorizon ?? "mid_term",
    status: taskStatus.status,
    stage: taskStatus.stage,
    progress: taskStatus.progress,
    statusMessage: taskStatus.status_message ?? existing?.statusMessage ?? null,
    errorMessage: taskStatus.error_message ?? existing?.errorMessage ?? null,
    marketSummary: taskStatus.result?.market_summary ?? existing?.marketSummary ?? null,
    createdAt: existing?.createdAt ?? fallback?.createdAt ?? now,
    updatedAt: now,
  });
}

export function updateHistoryFromResult(taskId: number, result: AnalysisResponse) {
  const existing = readEntries().find((item) => item.taskId === taskId);
  const now = new Date().toISOString();

  upsertAnalysisHistoryEntry({
    taskId,
    investmentAmount: existing?.investmentAmount ?? result.investment_amount,
    analysisDate: existing?.analysisDate ?? result.analysis_date,
    riskProfile: existing?.riskProfile ?? result.risk_profile,
    investmentHorizon: existing?.investmentHorizon ?? result.investment_horizon,
    status: "completed",
    stage: "completed",
    progress: 100,
    statusMessage: "分析完成，正在准备结果页面",
    errorMessage: null,
    marketSummary: result.market_summary,
    createdAt: existing?.createdAt ?? now,
    updatedAt: now,
  });
}
