import { test, expect } from '@playwright/test';

// These tests expect the backend pipeline to be up, and .env to have NEXT_PUBLIC_API_URL/backends correct.

test('Ingest PDF and generate analyst note with provenance', async ({ page }) => {
  // Go to admin ingestion UI and upload a sample file
  await page.goto('http://localhost:3000/admin');
  const input = await page.waitForSelector('input[type="file"]');
  await input.setInputFiles('./samples/CLSA - RIL.pdf');
  await page.click('button:has-text("Upload")');
  await expect(page.locator('text=Queued for ingestion')).toBeVisible({ timeout: 10000 });
  // Let the pipeline complete (ideally poll queue in a loop)
  await page.waitForTimeout(6000);

  // After ingestion, go to research viewer for RIL
  await page.goto('http://localhost:3000/research');
  await page.fill('input', 'RIL');
  await page.click('button:has-text("Fetch")');
  await expect(page.locator('text=Research Report Viewer')).toBeVisible({ timeout: 10000 });

  // Check analyst note & evidence links
  const note = await page.waitForSelector('text=Key Evidences', { timeout: 10000 });
  const items = await page.locator('ul >> text=Source:').all();

  expect(items.length).toBeGreaterThanOrEqual(3); // At least 3 evidence entries

  // Each evidence maps to a PDF's page
  for (let i = 0; i < items.length; ++i) {
    const txt = await items[i].textContent();
    expect(txt).toMatch(/Source: .+\.pdf, Page \d+/);
  }
});

test('Backtest API: SMA cross returns performance metrics', async ({ request }) => {
  const res = await request.post('http://localhost:8000/api/backtest', {
    data: {
      ticker: "AMZN",
      strategy: "Buy when 50-day SMA crosses above 200-day SMA",
      start: "2023-01-01",
      end: "2025-01-01"
    }
  });
  expect(res.ok()).toBeTruthy();
  const data = await res.json();
  expect(data).toHaveProperty("results");
  expect(data).toHaveProperty("metrics");
  // Example metric keys
  expect(Object.keys(data.metrics)).toEqual(
    expect.arrayContaining(["total_return", "drawdown", "sharpe"])
  );
});