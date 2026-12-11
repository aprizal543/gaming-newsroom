import { expect, test } from "@playwright/test";
import { mkdir } from "node:fs/promises";
import path from "node:path";

const screenshots = path.resolve(process.cwd(), "../../docs/design/screenshots");

test("responsive overview has no horizontal overflow and captures review widths", async ({ page }) => {
  await mkdir(screenshots, { recursive: true });
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto("/dashboard");
  await expect(page.getByRole("heading", { name: "Good morning, Arif" })).toBeVisible();
  for (const width of [360, 375, 390, 768, 1024, 1280, 1440, 1920]) {
    await page.setViewportSize({ width, height: 900 });
    await page.reload();
    const layout = await page.evaluate(() => ({ viewport: document.documentElement.clientWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth, shell: Math.round(document.querySelector(".app-shell")!.getBoundingClientRect().width) }));
    expect(layout.shell).toBe(layout.viewport);
    expect(layout.document, `document overflow at ${width}px: ${JSON.stringify(layout)}`).toBeLessThanOrEqual(layout.viewport);
    expect(layout.body, `body overflow at ${width}px: ${JSON.stringify(layout)}`).toBeLessThanOrEqual(layout.viewport);
    if (width <= 390) {
      const table = await page.locator(".queue-panel .table-scroll").evaluate((element) => ({ client: element.clientWidth, scroll: element.scrollWidth }));
      expect(table.scroll, `queue table overflow at ${width}px: ${JSON.stringify(table)}`).toBeLessThanOrEqual(table.client + 1);
    }
    await expect(page.getByRole("heading", { name: "Good morning, Arif" })).toBeVisible();
  }
  await page.setViewportSize({ width: 1440, height: 1000 });
  await expect(page.locator(".chart-wrap .recharts-surface")).toBeVisible();
  await page.screenshot({ path: path.join(screenshots, "overview-desktop.png"), fullPage: true });
  await page.setViewportSize({ width: 768, height: 1024 });
  await expect(page.locator(".chart-wrap .recharts-surface")).toBeVisible();
  await page.screenshot({ path: path.join(screenshots, "overview-tablet.png"), fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.locator(".chart-wrap .recharts-surface")).toBeVisible();
  await page.screenshot({ path: path.join(screenshots, "overview-mobile.png"), fullPage: true });
});

test("mobile navigation opens and closes with semantic controls", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/dashboard");
  await page.getByRole("button", { name: "Open navigation" }).click();
  await expect(page.getByRole("navigation", { name: "Main navigation" }).last()).toBeVisible();
  await page.getByRole("link", { name: /News discovery/ }).last().click();
  await expect(page.getByRole("heading", { name: "News discovery" })).toBeVisible();
  await expect(page.getByRole("dialog")).toHaveCount(0);
});

test("keyboard focus is visible and mobile navigation closes with Escape", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/dashboard");
  const menuButton = page.getByRole("button", { name: "Open navigation" });
  await menuButton.focus({ focusVisible: true });
  const focusStyle = await menuButton.evaluate((element) => getComputedStyle(element).outlineStyle);
  expect(focusStyle).toBe("solid");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toHaveCount(0);
});

test("demo filtering works and live mode does not silently reuse fixtures", async ({ page }) => {
  const pageErrors: string[] = [];
  const consoleErrors: string[] = [];
  const healthResponses: number[] = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));
  page.on("console", (message) => { if (message.type() === "error") consoleErrors.push(message.text()); });
  page.on("response", (response) => { if (response.url().includes("/api/v1/health/")) healthResponses.push(response.status()); });
  await page.goto("/discovery");
  await page.getByRole("textbox", { name: "Search news" }).fill("Winterlands");
  await expect(page.getByRole("link", { name: "Winterlands returns with a new squad survival event", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: /Patch 2.1.18/ })).toHaveCount(0);
  expect(pageErrors).toEqual([]);
  expect(consoleErrors).toEqual([]);
  await page.getByRole("checkbox", { name: "Use live API mode" }).check();
  await expect(page.getByText("Live data unavailable")).toBeVisible();
  await expect(page.locator(".health-pill")).toContainText(/API (offline|live|ready)/);
  if (process.env.PLAYWRIGHT_EXPECT_API_READY === "1") {
    await expect(page.locator(".health-pill")).toContainText("API ready");
  }
  await expect(page.getByRole("link", { name: "Winterlands returns with a new squad survival event", exact: true })).toHaveCount(0);
  expect(pageErrors).toEqual([]);
  expect(consoleErrors.every((message) => message.startsWith("Failed to load resource:") && (message.includes("ERR_CONNECTION_REFUSED") || message.includes("503"))), JSON.stringify(consoleErrors)).toBe(true);
  expect(healthResponses.length === 0 || healthResponses.some((status) => status === 200 || status === 503), JSON.stringify(healthResponses)).toBe(true);
});

test("all required routes render a named page heading", async ({ page }) => {
  for (const route of [
    "/dashboard", "/discovery", "/topics", "/articles", "/articles/demo-ml-01", "/visuals",
    "/editorial", "/calendar", "/workflows", "/sources", "/analytics", "/usage", "/logs", "/settings", "/login",
  ]) {
    await page.goto(route);
    await expect(page.locator("main h1"), `${route} should render a heading`).toBeVisible();
  }
});

test("live automation registry reads database state and keeps writes disabled", async ({ page }, testInfo) => {
  test.skip(process.env.PLAYWRIGHT_LIVE_API !== "1", "requires the local FastAPI and PostgreSQL integration");
  await page.goto("/workflows");
  await page.getByRole("checkbox", { name: "Use live API mode" }).check();
  await expect(page.getByRole("heading", { name: "Live automation" })).toBeVisible();
  await expect(page.getByText("WF-00", { exact: true })).toBeVisible();
  await expect(page.getByRole("button", { name: "Run disabled" })).toBeDisabled();
  await expect(page.getByText(/Online|Offline/).first()).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath("live-automation.png"), fullPage: true });
});
