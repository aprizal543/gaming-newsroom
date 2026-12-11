import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { DiscoveryPage, WorkflowsPage } from "./pages";

describe("dashboard prototype", () => {
  it("labels fixture mode and filters discovery signals", () => {
    render(<MemoryRouter><DiscoveryPage mode="DEMO" /></MemoryRouter>);
    expect(screen.getByText("DEMO DATA")).toBeInTheDocument();
    expect(screen.getByText("Winterlands returns with a new squad survival event")).toBeInTheDocument();
    fireEvent.change(screen.getByRole("textbox", { name: "Search news" }), { target: { value: "Winterlands" } });
    expect(screen.getByText("Winterlands returns with a new squad survival event")).toBeInTheDocument();
    expect(screen.queryByText("Patch 2.1.18 adjusts ranked matchmaking and emblem balance")).not.toBeInTheDocument();
  });

  it("does not expose fixture stories in live mode", () => {
    render(<MemoryRouter><DiscoveryPage mode="LIVE" /></MemoryRouter>);
    expect(screen.getByText("Live data unavailable")).toBeInTheDocument();
    expect(screen.queryByText("Winterlands returns with a new squad survival event")).not.toBeInTheDocument();
  });

  it("keeps workflow demo runs visibly local", async () => {
    render(<MemoryRouter><WorkflowsPage mode="DEMO" /></MemoryRouter>);
    fireEvent.click(screen.getAllByRole("button", { name: "Run demo" })[0]);
    expect(screen.getByText("WF-00 started in local demo mode.")).toBeInTheDocument();
  });
});
