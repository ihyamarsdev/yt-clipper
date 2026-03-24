import React from "react";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import HomePage from "../../src/app/page";

describe("Home page", () => {
  it("renders the landing page with generator and clips calls to action", () => {
    render(<HomePage />);

    expect(
      screen.getByRole("heading", {
        name: /Intelligent Video Summarization/i,
      }),
    ).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: /Start Processing/i })[0]).toHaveAttribute("href", "/generate");
    expect(screen.getByRole("link", { name: /View Exports/i })).toHaveAttribute("href", "/clips");
  });
});
