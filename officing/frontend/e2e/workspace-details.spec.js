import { test, expect } from '@playwright/test'
import {createTestWorkspace, deleteTestWorkspace} from './helpers/workspace.js'

test('workspace details page is displayed', async ({ page }) => {
    await page.goto('/Workspaces/1/')

    await expect(
        page.getByRole('heading', {
            name: 'Workspace details',
        })
    ).toBeVisible()
})

test('admin can edit workspace daily rate and availability', async ({
                                                                        page,
                                                                        request,
                                                                    }) => {
    const workspace = await createTestWorkspace(request)

    try {
        await page.goto(`/Workspaces/${workspace.id}/`)

        await page.getByRole('button', { name: 'Edit workspace' }).click()

        await page.locator('input[name="daily_rate"]').fill('175')

        await page.locator('input[name="is_available"]').uncheck()

        await page.getByRole('button', { name: 'Save changes' }).click()

        await expect(page.getByText('175.00')).toBeVisible()
        await expect(page.getByText('Unavailable')).toBeVisible()
    } finally {
        await deleteTestWorkspace(request, workspace.id)
    }
})

test('cancel editing does not save changes', async ({ page, request }) => {
    const workspace = await createTestWorkspace(request)

    try {
        await page.goto(`/Workspaces/${workspace.id}/`)

        await page.getByRole('button', { name: 'Edit workspace' }).click()

        await page.locator('input[name="daily_rate"]').fill('250')

        await page.getByRole('button', { name: 'Cancel' }).click()

        await expect(page.getByText('150.00')).toBeVisible()
        await expect(page.getByText('250.00')).not.toBeVisible()
    } finally {
        await deleteTestWorkspace(request, workspace.id)
    }
})

test('admin can delete an available workspace', async ({ page, request }) => {
    const workspace = await createTestWorkspace(request)

    try {
        await page.goto(`/Workspaces/${workspace.id}/`)

        await expect(page.getByText('Available')).toBeVisible()

        page.on('dialog', dialog => dialog.accept())

        await page.getByRole('button', { name: 'Delete workspace' }).click()

        await expect(page).toHaveURL(/\/Workspaces\/$/)
    } finally {
        await deleteTestWorkspace(request, workspace.id)
    }
})

test('cannot delete an unavailable workspace', async ({ page, request }) => {
    const workspace = await createTestWorkspace(request)

    try {
        // set Workspace as inactive
        const updateResponse = await request.patch(
            `/api/workspaces/${workspace.id}/`,
            {
                data: {
                    daily_rate: '150.00',
                    is_available: false,
                },
            }
        )

        expect(updateResponse.ok()).toBeTruthy()

        await page.goto(`/Workspaces/${workspace.id}/`)

        await expect(page.getByText('Unavailable')).toBeVisible()

        // delete button inactive
        await expect(
            page.getByRole('button', { name: 'Delete workspace' })
        ).toBeDisabled()
    } finally {
        await deleteTestWorkspace(request, workspace.id)
    }
})

test('daily rate validation prevents saving zero value', async ({ page, request }) => {
    const workspace = await createTestWorkspace(request)

    try {
        await page.goto(`/Workspaces/${workspace.id}/`)

        await page.getByRole('button', { name: 'Edit workspace' }).click()

        const dailyRateInput = page.locator('input[name="daily_rate"]')

        await dailyRateInput.fill('0')

        await page.getByRole('button', { name: 'Save changes' }).click()

        await expect(dailyRateInput).toBeVisible()

        // checking if correct value stayed
        await expect(page.getByText('150.00')).toBeVisible()
    } finally {
        await deleteTestWorkspace(request, workspace.id)
    }
})