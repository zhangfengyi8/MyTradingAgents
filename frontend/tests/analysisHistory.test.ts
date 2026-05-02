import { beforeEach, describe, expect, it } from "vitest";

import { listAnalysisHistory, recordAcceptedTask, updateHistoryFromResult, updateHistoryFromTaskStatus } from "../services/analysisHistory";

describe("analysisHistory", () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  it("records accepted tasks", () => {
    recordAcceptedTask(7, {
      investment_amount: 10000,
      analysis_date: "2026-04-07",
      risk_profile: "balanced",
      investment_horizon: "mid_term",
    });

    const items = listAnalysisHistory();
    expect(items).toHaveLength(1);
    expect(items[0].taskId).toBe(7);
    expect(items[0].progress).toBe(5);
  });

  it("updates running and completed snapshots", () => {
    recordAcceptedTask(8, {
      investment_amount: 20000,
      analysis_date: "2026-04-08",
      risk_profile: "balanced",
      investment_horizon: "mid_term",
    });

    updateHistoryFromTaskStatus(8, {
      task_id: 8,
      status: "running",
      stage: "market_scan",
      progress: 30,
      status_message: "扫描中",
      result: null,
      error_message: null,
    });

    updateHistoryFromResult(8, {
      analysis_date: "2026-04-08",
      investment_amount: 20000,
      risk_profile: "balanced",
      investment_horizon: "mid_term",
      market_summary: "summary",
      recommended_portfolio: [],
      cash_ratio: 0.1,
      cash_amount: 2000,
      buying_instructions: [],
      risk_disclaimer: "note",
      status: "completed",
      warnings: [],
    });

    const items = listAnalysisHistory();
    expect(items[0].status).toBe("completed");
    expect(items[0].marketSummary).toBe("summary");
    expect(items[0].progress).toBe(100);
  });
});
