import { test, expect } from '@playwright/test'

test('dashboard shows API data and changes the selected period', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText('Sample data', { exact: true })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Event activity' })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Recent events' })).toBeVisible()
  await expect(page.locator('tbody tr')).toHaveCount(8)
  const response = page.waitForResponse(response => response.url().includes('/api/dashboard?days=14'))
  await page.getByLabel('TIME RANGE').selectOption('14')
  expect((await response).status()).toBe(200)
  await expect(page.getByRole('img', { name: 'Daily events for the last 14 days' })).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy()
})

test('mobile has no horizontal overflow and shows data', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await expect(page.getByText('Sample data', { exact: true })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Services' })).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy()
  expect(await page.locator('.table-scroll').evaluate(el => el.scrollWidth <= el.clientWidth)).toBeTruthy()
  const status = page.getByRole('columnheader', { name: 'STATUS' })
  await status.scrollIntoViewIfNeeded()
  await expect(status).toBeInViewport()
})

test('an API failure is visible and can be retried', async ({ page }) => {
  await page.route('**/api/dashboard?*', route => route.fulfill({ status: 503, body: '{}' }))
  await page.goto('/')
  await expect(page.getByRole('alert')).toContainText('Could not load data')
  await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible()
})
