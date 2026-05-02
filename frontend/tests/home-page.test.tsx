import React from "react";
import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import Page from "../app/page";

const pushMock = vi.fn();

vi.mock("next/navigation", () => ({
  useRouter: () => ({
    push: pushMock,
  }),
}));

describe("home page", () => {
  it("submits amount and date into progress route", () => {
    pushMock.mockReset();

    render(<Page />);

    fireEvent.change(screen.getByLabelText("可投资金额"), {
      target: { value: "25000" },
    });
    fireEvent.change(screen.getByLabelText("分析日期"), {
      target: { value: "2026-04-07" },
    });
    fireEvent.click(screen.getByRole("button", { name: "开始分析" }));

    expect(pushMock).toHaveBeenCalledWith(
      "/progress?amount=25000&date=2026-04-07&risk=balanced&horizon=mid_term"
    );
  });
});
