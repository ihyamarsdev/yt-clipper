import React from "react";
import { describe, expect, it, vi } from "vitest";

const redirect = vi.fn();

vi.mock("next/navigation", () => ({
  redirect,
}));

describe("Auto clip page redirect", () => {
  it("redirects legacy /auto-clip route to the dedicated generator page", async () => {
    const mod = await import("../../src/app/auto-clip/page");

    mod.default();

    expect(redirect).toHaveBeenCalledWith("/generate");
  });
});
