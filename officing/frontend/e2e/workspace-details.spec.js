import { test, expect } from '@playwright/test'

test('workspace details page is displayed', async ({ page }) => {
    await page.goto('/Workspaces/1/')

    await expect(
        page.getByRole('heading', {
            name: 'Workspace details',
        })
    ).toBeVisible()
})

test('admin can edit workspace daily rate and availability', async ({ page }) => {
    await page.goto('/Workspaces/1/')

    await page.getByRole('button', { name: 'Edit workspace' }).click()

    const dailyRateInput = page.locator('input[name="daily_rate"]')
    await dailyRateInput.fill('175')

    const availabilityCheckbox = page.locator('input[name="is_available"]')
    await availabilityCheckbox.uncheck()

    await page.getByRole('button', { name: 'Save changes' }).click()

    await expect(page.getByText('175.00')).toBeVisible()
    await expect(page.getByText('Unavailable')).toBeVisible()
})