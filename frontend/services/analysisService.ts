import type {
  AnalysisResponse,
  AnalysisTaskAccepted,
  AnalysisTaskStatus,
  SyncAnalysisResponse,
} from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "";
const BASE_PATH = `${API_BASE_URL}/api/v1/analysis`;

async function fetcher<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || response.statusText);
  }
  return response.json() as Promise<T>;
}

export interface RunAnalysisPayload {
  investment_amount: number;
  analysis_date: string;
  risk_profile?: string;
  investment_horizon?: string;
  max_candidates?: number;
}

export async function getDemoAnalysis(): Promise<AnalysisResponse> {
  const response = await fetcher<SyncAnalysisResponse>(`${BASE_PATH}/demo`);
  return response.result;
}

export async function runAnalysis(payload: RunAnalysisPayload): Promise<AnalysisResponse> {
  const response = await fetcher<SyncAnalysisResponse>(`${BASE_PATH}/run`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return response.result;
}

export async function createAnalysisTask(payload: RunAnalysisPayload): Promise<AnalysisTaskAccepted> {
  return fetcher<AnalysisTaskAccepted>(`${BASE_PATH}/tasks`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getAnalysisTask(taskId: number): Promise<AnalysisTaskStatus> {
  return fetcher<AnalysisTaskStatus>(`${BASE_PATH}/tasks/${taskId}`);
}
