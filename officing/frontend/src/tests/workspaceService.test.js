import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { apiRequest } from '../services/api.js'
import {
    getAll,
    getById,
    create,
    update,
    deleteWorkspace,
} from '../services/workspaceService.js'

vi.mock('../services/api.js', () => ({
    apiRequest: vi.fn(),
}))

describe('workspaceService', () => {
    beforeEach(() => {
        vi.clearAllMocks()
    })

    afterEach(() => {
        vi.resetAllMocks()
    })

    describe('getAll()', () => {
        it('sends GET request to the first page of workspaces', async () => {
            apiRequest.mockResolvedValue([])

            await getAll()

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/?page=1&page_size=10',
            )
        })

        it('returns the list of workspaces', async () => {
            const workspaces = [
                { id: 1, city: 'Gdynia' },
                { id: 2, city: 'Gdańsk' },
            ]

            apiRequest.mockResolvedValue(workspaces)

            const result = await getAll()

            expect(result).toEqual(workspaces)
        })

        it('propagates API errors', async () => {
            const error = new Error('Server error')
            apiRequest.mockRejectedValue(error)

            await expect(getAll()).rejects.toBe(error)
        })

        it('requests the first page with the default page size', async () => {
            apiRequest.mockResolvedValue({
                workspaces: [],
                page: 1,
                page_size: 10,
                total_results: 0,
                has_next: false,
            })

            await getAll()

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/?page=1&page_size=10'
            )
        })

        it('requests the specified page', async () => {
            apiRequest.mockResolvedValue({
                workspaces: [],
                page: 2,
                page_size: 10,
                total_results: 0,
                has_next: false,
            })

            await getAll(2)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/?page=2&page_size=10'
            )
        })

        it('requests the specified page size', async () => {
            apiRequest.mockResolvedValue({
                workspaces: [],
                page: 1,
                page_size: 5,
                total_results: 0,
                has_next: false,
            })

            await getAll(1, 5)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/?page=1&page_size=5'
            )
        })

        it('requests the specified page and page size together', async () => {
            apiRequest.mockResolvedValue({
                workspaces: [],
                page: 3,
                page_size: 5,
                total_results: 15,
                has_next: false,
            })

            await getAll(3, 5)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/?page=3&page_size=5'
            )
        })
    })

    describe('getById()', () => {
        it('sends GET request to the workspace detail endpoint', async () => {
            apiRequest.mockResolvedValue({ id: 1 })

            await getById(1)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/1/',
            )
        })

        it('returns workspace details', async () => {
            const workspace = {
                id: 1,
                city: 'Gdynia',
                street: 'Świętojańska',
                street_number: '10',
            }

            apiRequest.mockResolvedValue(workspace)

            const result = await getById(1)

            expect(result).toEqual(workspace)
        })

        it('supports different workspace IDs', async () => {
            apiRequest.mockResolvedValue({ id: 25 })

            await getById(25)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/25/',
            )
        })

        it('propagates API errors', async () => {
            const error = new Error('Workspace not found')
            apiRequest.mockRejectedValue(error)

            await expect(getById(999)).rejects.toBe(error)
        })
    })

    describe('create()', () => {
        it('sends POST request with workspace data', async () => {
            const workspaceData = {
                city: 'Gdynia',
                street: 'Świętojańska',
                street_number: '10',
                postal_code: '81-001',
                daily_rate: '150.00',
                deposit: '300.00',
                owner_id: 1,
            }

            apiRequest.mockResolvedValue({ id: 1, ...workspaceData })

            await create(workspaceData)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/',
                {
                    method: 'POST',
                    body: workspaceData,
                },
            )
        })

        it('returns the created workspace', async () => {
            const workspaceData = {
                city: 'Gdynia',
                street: 'Świętojańska',
                street_number: '10',
                postal_code: '81-001',
                daily_rate: '150.00',
                deposit: '300.00',
                owner_id: 1,
            }

            const createdWorkspace = {
                id: 1,
                ...workspaceData,
            }

            apiRequest.mockResolvedValue(createdWorkspace)

            const result = await create(workspaceData)

            expect(result).toEqual(createdWorkspace)
        })

        it('propagates API validation errors', async () => {
            const error = new Error('Validation error')
            apiRequest.mockRejectedValue(error)

            await expect(
                create({ city: '' }),
            ).rejects.toBe(error)
        })
    })

    describe('update()', () => {
        it('sends PATCH request with workspace data', async () => {
            const workspaceData = {
                city: 'Sopot',
                daily_rate: '200.00',
            }

            apiRequest.mockResolvedValue({
                id: 1,
                ...workspaceData,
            })

            await update(1, workspaceData)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/1/',
                {
                    method: 'PATCH',
                    body: workspaceData,
                },
            )
        })

        it('returns the updated workspace', async () => {
            const workspaceData = {
                city: 'Sopot',
                daily_rate: '200.00',
            }

            const updatedWorkspace = {
                id: 1,
                ...workspaceData,
            }

            apiRequest.mockResolvedValue(updatedWorkspace)

            const result = await update(1, workspaceData)

            expect(result).toEqual(updatedWorkspace)
        })

        it('supports partial updates', async () => {
            const partialData = {
                daily_rate: '250.00',
            }

            apiRequest.mockResolvedValue({
                id: 1,
                daily_rate: '250.00',
            })

            await update(1, partialData)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/1/',
                {
                    method: 'PATCH',
                    body: partialData,
                },
            )
        })

        it('propagates API errors', async () => {
            const error = new Error('Update failed')
            apiRequest.mockRejectedValue(error)

            await expect(
                update(1, { city: 'Sopot' }),
            ).rejects.toBe(error)
        })
    })

    describe('deleteWorkspace()', () => {
        it('sends DELETE request to the workspace endpoint', async () => {
            apiRequest.mockResolvedValue(null)

            await deleteWorkspace(1)

            expect(apiRequest).toHaveBeenCalledWith(
                '/api/workspaces/1/',
                {
                    method: 'DELETE',
                },
            )
        })

        it('returns null after successful deletion', async () => {
            apiRequest.mockResolvedValue(null)

            const result = await deleteWorkspace(1)

            expect(result).toBeNull()
        })

        it('propagates API errors', async () => {
            const error = new Error('Permission denied')
            apiRequest.mockRejectedValue(error)

            await expect(
                deleteWorkspace(1),
            ).rejects.toBe(error)
        })
    })
})