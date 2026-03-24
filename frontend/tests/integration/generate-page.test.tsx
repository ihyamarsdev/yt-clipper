import React from "react";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("../../src/components/AutoClipAnalyzer", () => ({
  AutoClipAnalyzer: () => <div data-testid="auto-clip-analyzer">Analyzer placeholder</div>,
}));

import GeneratePage from "../../src/app/generate/page";

describe("Generate page", () => {
  it("renders the dedicated generator shell and reuses the analyzer component", () => {
    render(<GeneratePage />);

    expect(
      screen.getByRole("heading", {
        name: /Automated Video Analysis & Extraction/i,
      }),
    ).toBeInTheDocument();
    expect(screen.getByTestId("auto-clip-analyzer")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Back to landing/i })).toHaveAttribute("href", "/");
  });
});
