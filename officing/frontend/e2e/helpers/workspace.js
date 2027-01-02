export async function createTestWorkspace(request) {
    const uniqueNumber = Date.now().toString()

    const response = await request.post('/api/workspaces/', {
        data: {
            city: 'Gdynia',
            street: 'Testowa',
            street_number: uniqueNumber,
            postal_code: '81-001',
            daily_rate: '150.00',
            deposit: '300.00',
            owner_id: 1,
            is_available: true,
        },
    })

    if (!response.ok()) {
        throw new Error(
            `Workspace creation failed: ${response.status()} ${await response.text()}`
        )
    }

    return await response.json()
}

export async function deleteTestWorkspace(request, workspaceId) {
    const endpoint = `/api/workspaces/${workspaceId}/`

    const updateResponse = await request.patch(endpoint, {
        data: {
            daily_rate: '150.00',
            is_available: true,
        },
    })

    if (updateResponse.status() === 404) {
        return
    }

    if (!updateResponse.ok()) {
        const errorBody = await updateResponse.text()

        throw new Error(
            `Workspace cleanup failed during update: ${updateResponse.status()} - ${errorBody}`
        )
    }

    const deleteResponse = await request.delete(endpoint)

    if (!deleteResponse.ok() && deleteResponse.status() !== 404) {
        const errorBody = await deleteResponse.text()

        throw new Error(
            `Workspace cleanup failed during delete: ${deleteResponse.status()} - ${errorBody}`
        )
    }
}