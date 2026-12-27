import { expect, test } from "@playwright/test";

test("shows the response from the running backend", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByText("Backend 연결됨")).toBeVisible();
});

test("shows a successful backend health check", async ({ page }) => {
  await page.route("**/api/v1/health", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ data: { status: "ok" }, meta: {} }),
    });
  });

  await page.goto("/");

  await expect(page.getByText("Backend 연결됨")).toBeVisible();
});

test("shows an unavailable state when the backend request fails", async ({ page }) => {
  await page.route("**/api/v1/health", async (route) => {
    await route.fulfill({ status: 503, body: "Service unavailable" });
  });

  await page.goto("/");

  await expect(page.getByText("Backend 연결할 수 없음")).toBeVisible();
  await expect(page.getByRole("button", { name: "다시 확인" })).toBeVisible();
});
