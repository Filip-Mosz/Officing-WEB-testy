import {describe, it, expect, vi, beforeEach} from 'vitest'
import {render, screen} from '@testing-library/react'

import WorkspaceDetails from '../components/workspaces/WorkspaceDetails.jsx'
import * as workspaceService from '../services/workspaceService.js'
import {ApiError} from '../services/apiErrors.js'

vi.mock('../services/workspaceService.js', () => ({
    getAll: vi.fn(),
    getById: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
    deleteWorkspace: vi.fn(),
}))

const mockWorkspace = {
    id: 10,
    address: 'Gdynia, Świętojańska 10',
    daily_rate: '100.00',
    deposit: '20.00',
    is_available: true,
    owner: {
        owner_id: 1,
        name: 'Mocked Owner',
    },
}

describe('WorkspaceDetails', () => {
    beforeEach(() => {
        vi.clearAllMocks()
    })

    //workspace details
    it('loads workspace details using the provided ID', async () => {
        workspaceService.getById.mockResolvedValue(
            mockWorkspace
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(workspaceService.getById).toHaveBeenCalledWith(10)

        expect(
            await screen.findByText(
                'Gdynia, Świętojańska 10'
            )
        ).toBeInTheDocument()
    })

    it('displays the workspace address', async () => {
        workspaceService.getById.mockResolvedValue(
            mockWorkspace
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            await screen.findByText(
                'Gdynia, Świętojańska 10'
            )
        ).toBeInTheDocument()
    })

    it('displays the daily rate', async () => {
        workspaceService.getById.mockResolvedValue(
            mockWorkspace
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            await screen.findByText('100.00')
        ).toBeInTheDocument()
    })

    it('displays the deposit', async () => {
        workspaceService.getById.mockResolvedValue(
            mockWorkspace
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            await screen.findByText('20.00')
        ).toBeInTheDocument()
    })

    it('displays the availability status', async () => {
        workspaceService.getById.mockResolvedValue(
            mockWorkspace
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            await screen.findByText(/available/i)
        ).toBeInTheDocument()
    })

    it('displays unavailable status when workspace is not available', async () => {
        workspaceService.getById.mockResolvedValue({
            ...mockWorkspace,
            is_available: false,
        })

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            await screen.findByText(/unavailable/i)
        ).toBeInTheDocument()
    })

    it('loads details for the requested workspace ID', async () => {
        workspaceService.getById.mockResolvedValue(
            mockWorkspace
        )

        render(<WorkspaceDetails workspaceId={10} />)

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        expect(workspaceService.getById).toHaveBeenCalledTimes(1)
        expect(workspaceService.getById).toHaveBeenCalledWith(10)
    })

    //loading
    it('displays a loading indicator while fetching details', () => {
        workspaceService.getById.mockReturnValue(
            new Promise(() => {})
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            screen.getByText(/loading/i)
        ).toBeInTheDocument()
    })

    //not found
    it('displays a not found message when workspace does not exist', async () => {
        workspaceService.getById.mockRejectedValue(
            new ApiError(
                'Workspace not found',
                404,
                null
            )
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            await screen.findByText(/workspace not found/i)
        ).toBeInTheDocument()
    })

    //error
    it('displays an error message when API request fails', async () => {
        workspaceService.getById.mockRejectedValue(
            new Error('Network error')
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            await screen.findByText(/failed to load workspace/i)
        ).toBeInTheDocument()
    })

    it('does not display workspace details after a loading error', async () => {
        workspaceService.getById.mockRejectedValue(
            new Error('Network error')
        )

        render(<WorkspaceDetails workspaceId={10} />)

        await screen.findByText(/failed to load workspace/i)

        expect(
            screen.queryByText(
                'Gdynia, Świętojańska 10'
            )
        ).not.toBeInTheDocument()
    })

    it('displays the workspace owner', async () => {
        workspaceService.getById.mockResolvedValue(
            mockWorkspace
        )

        render(<WorkspaceDetails workspaceId={10} />)

        expect(
            await screen.findByText('Mocked Owner')
        ).toBeInTheDocument()
    })
})