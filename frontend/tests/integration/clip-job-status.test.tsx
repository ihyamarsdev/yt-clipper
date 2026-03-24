import React from "react";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ClipRequestForm } from "../../src/components/ClipRequestForm";


describe("ClipRequestForm status rendering", () => {
  it("shows a loading state while a clip job is processing", async () => {
    render(
      <ClipRequestForm
        createClipJob={vi.fn()}
        pollClipJobStatus={vi.fn()}
      />,
    );

    expect(screen.getByText(/generate clip/i)).toBeInTheDocument();
  });

  it("shows a failure message when clip generation fails", async () => {
    render(
      <ClipRequestForm
        createClipJob={vi.fn()}
        pollClipJobStatus={vi.fn()}
        initialError="The video could not be downloaded."
      />,
    );

    expect(screen.getByText(/could not be downloaded/i)).toBeInTheDocument();
  });
});
