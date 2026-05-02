import { describe, expect, it, vi, beforeEach } from "vitest";

import { createAnalysisTask, getAnalysisTask, getDemoAnalysis, runAnalysis } from "../services/analysisService";

const fetchMock = vi.fn();

global.fetch = fetchMock as unknown as typeof fetch;

describe("analysisService", () => {
  beforeEach(() => {
    fetchMock.mockReset();
  });

  it("loads demo analysis", async () => {
    fetchMock.mockResolvedValue({
      ok: true,
      json: async () => ({
        mode: "sync",
        result: { market_summary: "demo-summary" },
      }),
    });

    const result = await getDemoAnalysis();

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/analysis/demo",
      expect.objectContaining({
        headers: { "Content-Type": "application/json" },
      })
    );
    expect(result.market_summary).toBe("demo-summary");
  });

  it("creates and polls analysis tasks", async () => {
    fetchMock
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          task_id: 12,
          status: "pending",
          stage: "queued",
          progress: 5,
          status_message: "任务已创建",
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          task_id: 12,
          status: "running",
          stage: "market_scan",
          progress: 40,
          status_message: "扫描中",
        }),
      });

    const accepted = await createAnalysisTask({
      investment_amount: 10000,
      analysis_date: "2026-04-07",
    });
    const status = await getAnalysisTask(12);

    expect(accepted.stage).toBe("queued");
    expect(status.stage).toBe("market_scan");
    expect(status.progress).toBe(40);
  });

  it("posts sync run payloads", async () => {
    fetchMock.mockResolvedValue({
      ok: true,
      json: async () => ({
        mode: "sync",
        result: { market_summary: "sync-summary" },
      }),
    });

    const result = await runAnalysis({
      investment_amount: 5000,
      analysis_date: "2026-04-07",
      risk_profile: "balanced",
    });

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/analysis/run",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({
          investment_amount: 5000,
          analysis_date: "2026-04-07",
          risk_profile: "balanced",
        }),
        headers: { "Content-Type": "application/json" },
      })
    );
    expect(result.market_summary).toBe("sync-summary");
  });

  it("throws readable api errors", async () => {
    fetchMock.mockResolvedValue({
      ok: false,
      text: async () => "backend exploded",
      statusText: "Internal Server Error",
    });

    await expect(getAnalysisTask(999)).rejects.toThrow("backend exploded");
  });
});
