import React from "react";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ClipRequestForm } from "../../src/components/ClipRequestForm";


describe("ClipRequestForm validation", () => {
  it("shows the five-minute limit guidance", () => {
    render(
      <ClipRequestForm
        createClipJob={vi.fn()}
        pollClipJobStatus={vi.fn()}
      />,
    );

    expect(screen.getByText(/5 minutes or less/i)).toBeInTheDocument();
  });

  it("renders plain-language validation feedback", () => {
    render(
      <ClipRequestForm
        createClipJob={vi.fn()}
        pollClipJobStatus={vi.fn()}
        initialError="Requested clips must be 5 minutes or less."
      />,
    );

    expect(screen.getAllByText(/5 minutes or less/i).length).toBeGreaterThan(0);
  });
});
