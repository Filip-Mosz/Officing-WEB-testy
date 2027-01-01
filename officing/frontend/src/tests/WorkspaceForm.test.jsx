import { describe, it, expect, vi, beforeEach } from 'vitest'
import {cleanup, render, screen, waitFor} from '@testing-library/react'
import userEvent from '@testing-library/user-event'

import WorkspaceForm from '../components/workspaces/WorkspaceForm.jsx'
import * as workspaceService from '../services/workspaceService.js'
import * as navigation from '../services/navigation.js'

vi.mock('../services/workspaceService.js', () => ({ create: vi.fn(), }))
vi.mock('../services/navigation.js', () => ({navigateTo: vi.fn(),}))

describe('WorkspaceForm', () => {
    beforeEach( () => {
        cleanup()
        vi.clearAllMocks()
    })

    async function fillValidForm(user) {
        await user.type(screen.getByLabelText(/city/i), 'Gdynia')
        await user.type(screen.getByLabelText(/^street$/i), 'Świętojańska')
        await user.type(screen.getByLabelText(/street number/i), '10')
        await user.type(screen.getByLabelText(/postal code/i), '81-001')
        await user.type(screen.getByLabelText(/daily rate/i), '150')
        await user.type(screen.getByLabelText(/deposit/i), '300')
        await user.type(screen.getByLabelText(/owner id/i), '1')
    }

    it('sends valid workspace data to the API', async () => {
        const user = userEvent.setup();

        workspaceService.create.mockResolvedValue({
            id: 1,
            address: 'Gdynia, Świętojańska 10'
        })

        render(<WorkspaceForm />);

        await fillValidForm(user);

        await user.click(
            screen.getByRole('button', { name: /create workspace/i })
        )

        await waitFor(() => {
            expect(workspaceService.create).toHaveBeenCalledWith({
                city: 'Gdynia',
                street: 'Świętojańska',
                street_number: '10',
                postal_code: '81-001',
                daily_rate: '150.00',
                deposit: '300.00',
                owner_id: 1,
            })
        })

    })

    it('does not submit when city is empty', async () => {
        const user = userEvent.setup()

        render(<WorkspaceForm />)

        await user.type(screen.getByLabelText(/^street$/i), 'Świętojańska')
        await user.click(
            screen.getByRole('button', { name: /create workspace/i })
        )

        expect(
            await screen.findByText(/city is required/i)
        ).toBeInTheDocument()

        expect(workspaceService.create).not.toHaveBeenCalled()
    })

    it('does not submit when daily rate is zero', async () => {
        const user = userEvent.setup()

        render(<WorkspaceForm />)

        await fillValidForm(user)

        const dailyRate = screen.getByLabelText(/daily rate/i)

        await user.clear(dailyRate)
        await user.type(dailyRate, '0')

        await user.click(
            screen.getByRole('button', { name: /create workspace/i })
        )

        expect(
            await screen.findByText(/daily rate must be greater than zero/i)
        ).toBeInTheDocument()

        expect(workspaceService.create).not.toHaveBeenCalled()
    })

    it('sends deposit as zero when the field is empty', async () => {
        const user = userEvent.setup()

        workspaceService.create.mockResolvedValue({ id: 1 })

        render(<WorkspaceForm />)

        await fillValidForm(user)

        await user.clear(screen.getByLabelText(/deposit/i))

        await user.click(
            screen.getByRole('button', { name: /create workspace/i })
        )

        await waitFor(() => {
            expect(workspaceService.create).toHaveBeenCalledWith(
                expect.objectContaining({
                    deposit: '0.00',
                })
            )
        })
    })

    it('displays backend error when owner ID does not exist', async () => {
        const user = userEvent.setup()

        workspaceService.create.mockRejectedValue({
            message: 'Request validation failed.',
            data: {
                error: {
                    details: 'Owner does not exist.',
                },
            },
        })

        render(<WorkspaceForm />)

        await fillValidForm(user)

        await user.clear(screen.getByLabelText(/owner id/i))
        await user.type(screen.getByLabelText(/owner id/i), '99999')

        await user.click(
            screen.getByRole('button', { name: /create workspace/i })
        )

        expect(
            await screen.findByText(/owner does not exist/i)
        ).toBeInTheDocument()
    })

    it('displays success message after creating workspace', async () => {
        const user = userEvent.setup()

        workspaceService.create.mockResolvedValue({
            id: 1,
            address: 'Gdynia, Świętojańska 10',
        })

        render(<WorkspaceForm />)

        await fillValidForm(user)

        await user.click(
            screen.getByRole('button', { name: /^create workspace$/i })
        )

        expect(
            await screen.findByRole('status')
        ).toHaveTextContent(/workspace created successfully/i)
    })

    it('redirects to workspace details after successful creation', async () => {
        const user = userEvent.setup()

        workspaceService.create.mockResolvedValue({
            id: 42,
            address: 'Gdynia, Świętojańska 10',
        })

        render(<WorkspaceForm />)

        await fillValidForm(user)

        await user.click(
            screen.getByRole('button', { name: /create workspace/i })
        )

        await waitFor(() => {
            expect(navigation.navigateTo).toHaveBeenCalledWith(
                '/Workspaces/42/'
            )
        })
    })

})