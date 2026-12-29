import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { apiRequest } from '../services/api.js'

describe('API client', () => {
    beforeEach(() => {
        vi.stubGlobal('fetch', vi.fn())
    })

    afterEach(() => {
        vi.unstubAllGlobals()
    })

    describe('GET requests', () => {
        it('sends GET request with session credentials', async () => {
            fetch.mockResolvedValue({
                ok: true,
                status: 200,
                json: async () => ({ workspaces: [] }),
            })

            await apiRequest('/api/workspaces/')

            expect(fetch).toHaveBeenCalledWith(
                '/api/workspaces/',
                expect.objectContaining({
                    method: 'GET',
                    credentials: 'same-origin',
                }),
            )
        })

        it('returns parsed JSON response', async () => {
            const responseData = { workspaces: [] }

            fetch.mockResolvedValue({
                ok: true,
                status: 200,
                json: async () => responseData,
            })

            const result = await apiRequest('/api/workspaces/')

            expect(result).toEqual(responseData)
        })
    })

    describe('POST requests', () => {
        it('sends JSON data and CSRF token', async () => {
            vi.stubGlobal('document', {
                cookie: 'csrftoken=test-csrf-token',
            })

            fetch.mockResolvedValue({
                ok: true,
                status: 201,
                json: async () => ({ id: 1 }),
            })

            await apiRequest('/api/workspaces/', {
                method: 'POST',
                body: { city: 'Gdynia' },
            })

            expect(fetch).toHaveBeenCalledWith(
                '/api/workspaces/',
                expect.objectContaining({
                    method: 'POST',
                    credentials: 'same-origin',
                    headers: expect.objectContaining({
                        'Content-Type': 'application/json',
                        'X-CSRFToken': 'test-csrf-token',
                    }),
                    body: JSON.stringify({ city: 'Gdynia' }),
                }),
            )
        })
    })

    describe('DELETE requests', () => {
        it('handles HTTP 204 without parsing JSON', async () => {
            vi.stubGlobal('document', {
                cookie: 'csrftoken=test-csrf-token',
            })

            const json = vi.fn()

            fetch.mockResolvedValue({
                ok: true,
                status: 204,
                json,
            })

            const result = await apiRequest('/api/workspaces/1/', {
                method: 'DELETE',
            })

            expect(result).toBeNull()
            expect(json).not.toHaveBeenCalled()
        })
    })
})