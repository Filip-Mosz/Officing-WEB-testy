import {describe, it, expect, vi, beforeEach} from 'vitest'
import {render, screen} from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { waitFor } from '@testing-library/react'

import WorkspaceDetails from '../components/workspaces/WorkspaceDetails.jsx'
import * as workspaceService from '../services/workspaceService.js'
import {ApiError} from '../services/apiErrors.js'
import * as navigation from '../services/navigation.js'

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

    //editing
    it('opens the edit form', async () => {

        const user = userEvent.setup()

        workspaceService.getById.mockResolvedValue(
            mockWorkspace
        )

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /edit workspace/i,
            })
        )

        expect(
            screen.getByLabelText(/daily rate/i)
        ).toHaveValue(100)

    })


    it('updates workspace daily rate', async () => {

        const user = userEvent.setup()

        workspaceService.getById
            .mockResolvedValue(mockWorkspace)

        workspaceService.update.mockResolvedValue({
            ...mockWorkspace,
            daily_rate: '150.00',
        })

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /edit workspace/i,
            })
        )

        const dailyRate = screen.getByLabelText(
            /daily rate/i
        )

        await user.clear(dailyRate)

        await user.type(dailyRate, '150')

        await user.click(
            screen.getByRole('button', {
                name: /save changes/i,
            })
        )

        await waitFor(() => {

            expect(
                workspaceService.update
            ).toHaveBeenCalledWith(
                10,
                {
                    daily_rate: '150.00',
                    is_available: true,
                }
            )

        })

    })


    it('updates workspace availability', async () => {

        const user = userEvent.setup()

        workspaceService.getById
            .mockResolvedValue(mockWorkspace)

        workspaceService.update.mockResolvedValue({
            ...mockWorkspace,
            is_available: false,
        })

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /edit workspace/i,
            })
        )

        await user.click(
            screen.getByLabelText(/available/i)
        )

        await user.click(
            screen.getByRole('button', {
                name: /save changes/i,
            })
        )

        await waitFor(() => {

            expect(
                workspaceService.update
            ).toHaveBeenCalledWith(
                10,
                {
                    daily_rate: '100.00',
                    is_available: false,
                }
            )

        })

    })


    it('does not update workspace when daily rate is invalid', async () => {

        const user = userEvent.setup()

        workspaceService.getById
            .mockResolvedValue(mockWorkspace)

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /edit workspace/i,
            })
        )

        const dailyRate = screen.getByLabelText(
            /daily rate/i
        )

        await user.clear(dailyRate)

        await user.type(dailyRate, '0')

        await user.click(
            screen.getByRole('button', {
                name: /save changes/i,
            })
        )

        expect(
            await screen.findByText(
                /daily rate must be between/i
            )
        ).toBeInTheDocument()

        expect(
            workspaceService.update
        ).not.toHaveBeenCalled()

    })


    it('cancels workspace editing', async () => {

        const user = userEvent.setup()

        workspaceService.getById
            .mockResolvedValue(mockWorkspace)

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /edit workspace/i,
            })
        )

        await user.click(
            screen.getByRole('button', {
                name: /cancel/i,
            })
        )

        expect(
            screen.queryByLabelText(/daily rate/i)
        ).not.toBeInTheDocument()

    })


    it('deletes workspace after confirmation', async () => {

        const user = userEvent.setup()

        vi.spyOn(window, 'confirm')
            .mockReturnValue(true)

        workspaceService.getById
            .mockResolvedValue(mockWorkspace)

        workspaceService.deleteWorkspace
            .mockResolvedValue(null)

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /delete workspace/i,
            })
        )

        await waitFor(() => {

            expect(
                workspaceService.deleteWorkspace
            ).toHaveBeenCalledWith(10)

        })

        expect(
            navigation.navigateTo
        ).toHaveBeenCalledWith('/Workspaces/')

    })


    it('does not delete workspace when confirmation is cancelled', async () => {

        const user = userEvent.setup()

        vi.spyOn(window, 'confirm')
            .mockReturnValue(false)

        workspaceService.getById
            .mockResolvedValue(mockWorkspace)

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /delete workspace/i,
            })
        )

        expect(
            workspaceService.deleteWorkspace
        ).not.toHaveBeenCalled()

    })


    it('displays an error when deleting unavailable workspace', async () => {

        const user = userEvent.setup()

        vi.spyOn(window, 'confirm')
            .mockReturnValue(true)

        workspaceService.getById
            .mockResolvedValue(mockWorkspace)

        workspaceService.deleteWorkspace
            .mockRejectedValue({
                status: 409,
                message: 'Workspace is unavailable.',
            })

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /delete workspace/i,
            })
        )

        expect(
            await screen.findByText(
                /unavailable workspace cannot be deleted/i
            )
        ).toBeInTheDocument()

    })


    it('displays permission error when update is forbidden', async () => {

        const user = userEvent.setup()

        workspaceService.getById
            .mockResolvedValue(mockWorkspace)

        workspaceService.update
            .mockRejectedValue({
                status: 403,
                message: 'Permission denied.',
            })

        render(
            <WorkspaceDetails workspaceId={10} />
        )

        await screen.findByText(
            'Gdynia, Świętojańska 10'
        )

        await user.click(
            screen.getByRole('button', {
                name: /edit workspace/i,
            })
        )

        await user.click(
            screen.getByRole('button', {
                name: /save changes/i,
            })
        )

        expect(
            await screen.findByText(
                /do not have permission to update/i
            )
        ).toBeInTheDocument()

    })
})