import {describe, it, expect, vi, beforeEach, afterEach} from 'vitest'
import {apiRequest} from '../services/api.js'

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
                json: async () => ({workspaces: []}),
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
            const responseData = {workspaces: []}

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
            document.cookie = 'csrftoken=test-csrf-token; path=/'

            fetch.mockResolvedValue({
                ok: true,
                status: 201,
                json: async () => ({id: 1}),
            })

            await apiRequest('/api/workspaces/', {
                method: 'POST',
                body: {city: 'Gdynia'},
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
                    body: JSON.stringify({city: 'Gdynia'}),
                }),
            )
        })
    })

    describe('DELETE requests', () => {
        it('handles HTTP 204 without parsing JSON', async () => {
            document.cookie = 'csrftoken=test-csrf-token; path=/'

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

    describe('HTTP errors', () => {
        it('throws ApiError for HTTP 400', async () => {
            fetch.mockResolvedValue({
                ok: false,
                status: 400,
                json: async () => ({
                    detail: 'Validation error',
                }),
            })

            await expect(
                apiRequest('/api/workspaces/'),
            ).rejects.toMatchObject({
                name: 'ApiError',
                message: 'Validation error',
                status: 400,
                data: {
                    detail: 'Validation error',
                },
            })
        })

        it('throws ApiError for HTTP 401', async () => {
            fetch.mockResolvedValue({
                ok: false,
                status: 401,
                json: async () => ({
                    detail: 'Authentication credentials were not provided.',
                }),
            })

            await expect(
                apiRequest('/api/workspaces/'),
            ).rejects.toMatchObject({
                name: 'ApiError',
                status: 401,
            })
        })

        it('throws ApiError for HTTP 403', async () => {
            fetch.mockResolvedValue({
                ok: false,
                status: 403,
                json: async () => ({
                    detail: 'Permission denied.',
                }),
            })

            await expect(
                apiRequest('/api/workspaces/'),
            ).rejects.toMatchObject({
                name: 'ApiError',
                status: 403,
            })
        })

        it('throws ApiError for HTTP 404', async () => {
            fetch.mockResolvedValue({
                ok: false,
                status: 404,
                json: async () => ({
                    detail: 'Not found.',
                }),
            })

            await expect(
                apiRequest('/api/workspaces/999/'),
            ).rejects.toMatchObject({
                name: 'ApiError',
                status: 404,
            })
        })

        it('throws ApiError for HTTP 500', async () => {
            fetch.mockResolvedValue({
                ok: false,
                status: 500,
                json: async () => ({
                    detail: 'Internal server error.',
                }),
            })

            await expect(
                apiRequest('/api/workspaces/'),
            ).rejects.toMatchObject({
                name: 'ApiError',
                status: 500,
            })
        })

        it('uses message field when detail is not available', async () => {
            fetch.mockResolvedValue({
                ok: false,
                status: 400,
                json: async () => ({
                    message: 'Invalid workspace data.',
                }),
            })

            await expect(
                apiRequest('/api/workspaces/'),
            ).rejects.toMatchObject({
                message: 'Invalid workspace data.',
                status: 400,
            })
        })

        it('uses default message when error response has no detail or message', async () => {
            fetch.mockResolvedValue({
                ok: false,
                status: 500,
                json: async () => ({}),
            })

            await expect(
                apiRequest('/api/workspaces/'),
            ).rejects.toMatchObject({
                message: 'Request failed with status 500',
                status: 500,
            })
        })
    })

    describe('CSRF protection', () => {
        it('sends CSRF token with PATCH request', async () => {
            document.cookie = 'csrftoken=patch-csrf-token; path=/'

            fetch.mockResolvedValue({
                ok: true,
                status: 200,
                json: async () => ({ id: 1 }),
            })

            await apiRequest('/api/workspaces/1/', {
                method: 'PATCH',
                body: { city: 'Gdynia' },
            })

            expect(fetch).toHaveBeenCalledWith(
                '/api/workspaces/1/',
                expect.objectContaining({
                    method: 'PATCH',
                    headers: expect.objectContaining({
                        'X-CSRFToken': 'patch-csrf-token',
                    }),
                }),
            )
        })

        it('does not send CSRF header when token is missing', async () => {
            document.cookie = 'csrftoken=; Max-Age=0; path=/' //way for 'deleting' cookie we don't want to find
            document.cookie = 'other-cookie=value; path=/'

            fetch.mockResolvedValue({
                ok: true,
                status: 201,
                json: async () => ({ id: 1 }),
            })

            await apiRequest('/api/workspaces/', {
                method: 'POST',
                body: { city: 'Gdynia' },
            })

            const [, requestOptions] = fetch.mock.calls[0]

            expect(requestOptions.headers).not.toHaveProperty('X-CSRFToken')
        })
    })

    describe('FormData requests', () => {
        it('sends FormData without JSON serialization or Content-Type header', async () => {
            const formData = new FormData()
            formData.append('city', 'Gdynia')

            fetch.mockResolvedValue({
                ok: true,
                status: 201,
                json: async () => ({ id: 1 }),
            })

            await apiRequest('/api/workspaces/', {
                method: 'POST',
                body: formData,
            })

            const [, requestOptions] = fetch.mock.calls[0]

            expect(requestOptions.body).toBe(formData)
            expect(requestOptions.headers).not.toHaveProperty('Content-Type')
            expect(requestOptions.headers).not.toHaveProperty('X-CSRFToken')
        })
    })

    describe('Network errors', () => {
        it('propagates network errors', async () => {
            const networkError = new TypeError('Failed to fetch')

            fetch.mockRejectedValue(networkError)

            await expect(
                apiRequest('/api/workspaces/'),
            ).rejects.toBe(networkError)
        })
    })

})