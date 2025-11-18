import { test, expect } from '@playwright/test';

test.describe('RIL Research Report Demo', () => {
  test('should generate complete research report for RIL', async ({ page }) => {
    // Navigate to home page
    await page.goto('http://localhost:3000');
    
    // Enter ticker
    const tickerInput = page.locator('input[placeholder*="ticker"]');
    await tickerInput.fill('RIL');
    
    // Click generate button
    const generateButton = page.locator('button:has-text("Generate Report")');
    await generateButton.click();
    
    // Wait for job to be created
    await expect(page.locator('text=Generating')).toBeVisible({ timeout: 5000 });
    
    // Wait for report to complete (polling)
    let reportComplete = false;
    let attempts = 0;
    const maxAttempts = 60; // 60 seconds timeout
    
    while (!reportComplete && attempts < maxAttempts) {
      await page.waitForTimeout(1000);
      
      // Check if report is displayed
      const reportVisible = await page.locator('text=Executive Summary').isVisible().catch(() => false);
      if (reportVisible) {
        reportComplete = true;
        break;
      }
      
      attempts++;
    }
    
    // Verify report is generated
    expect(reportComplete).toBe(true);
    
    // Verify executive summary exists
    await expect(page.locator('text=Executive Summary')).toBeVisible();
    
    // Verify rating is present
    const rating = page.locator('text=/Buy|Hold|Sell/i');
    await expect(rating).toBeVisible();
    
    // Verify price target is present
    const priceTarget = page.locator('text=/Price Target|Target Price/i');
    await expect(priceTarget).toBeVisible();
    
    // Verify key drivers section
    await expect(page.locator('text=/Key Drivers|Drivers/i')).toBeVisible();
    
    // Verify key risks section
    await expect(page.locator('text=/Key Risks|Risks/i')).toBeVisible();
    
    // Verify evidence section exists
    const evidenceSection = page.locator('text=/Evidence|Provenance/i');
    await expect(evidenceSection).toBeVisible({ timeout: 10000 });
    
    // Verify PDF download button exists
    const pdfButton = page.locator('button:has-text("Download PDF")');
    await expect(pdfButton).toBeVisible();
  });
  
  test('should show evidence popover on claim hover', async ({ page }) => {
    // Assume report is already generated (from previous test or setup)
    await page.goto('http://localhost:3000/report/RIL');
    
    // Wait for report to load
    await page.waitForSelector('text=Executive Summary', { timeout: 30000 });
    
    // Find a numeric claim (simplified - in production, use more specific selectors)
    const numericClaim = page.locator('text=/\\$[0-9]+|₹[0-9]+/').first();
    
    if (await numericClaim.isVisible()) {
      // Hover over claim
      await numericClaim.hover();
      
      // Check if evidence popover appears
      const popover = page.locator('[class*="popover"], [class*="evidence"]');
      await expect(popover).toBeVisible({ timeout: 2000 });
    }
  });
  
  test('should download PDF successfully', async ({ page }) => {
    await page.goto('http://localhost:3000/report/RIL');
    
    // Wait for report
    await page.waitForSelector('text=Executive Summary', { timeout: 30000 });
    
    // Set up download listener
    const [download] = await Promise.all([
      page.waitForEvent('download'),
      page.locator('button:has-text("Download PDF")').click()
    ]);
    
    // Verify download
    expect(download.suggestedFilename()).toContain('.pdf');
    
    // Verify file is not empty
    const path = await download.path();
    if (path) {
      const fs = require('fs');
      const stats = fs.statSync(path);
      expect(stats.size).toBeGreaterThan(0);
    }
  });
});

