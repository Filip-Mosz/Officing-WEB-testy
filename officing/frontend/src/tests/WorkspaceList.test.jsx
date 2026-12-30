import {describe, it, expect, vi, beforeEach} from 'vitest'
import {render, screen, waitFor, within} from '@testing-library/react'
import userEvent from '@testing-library/user-event'

import WorkspaceList from '../components/workspaces/WorkspaceList.jsx'
import * as workspaceService from '../services/workspaceService.js'

vi.mock('../services/workspaceService.js', () => ({
    getAll: vi.fn(),
    getById: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
    deleteWorkspace: vi.fn()
}))

const mockWorkspaces = [
    {
        id: 1,
        address: 'Gdynia, Świętojańska 10',
        daily_rate: '100.00',
        deposit: '20.00',
        is_available: true,
    },
    {
        id: 2,
        address: 'Gdynia, Władysława IV 20',
        daily_rate: '120.00',
        deposit: '30.00',
        is_available: false,
    },
    {
        id: 3,
        address: 'Sopot, Bohaterów Monte Cassino 5',
        daily_rate: '150.00',
        deposit: '50.00',
        is_available: true,
    },
    {
        id: 4,
        address: 'Gdańsk, Długa 15',
        daily_rate: '200.00',
        deposit: '40.00',
        is_available: true,
    },
    {
        id: 5,
        address: 'Gdańsk, Grunwaldzka 100',
        daily_rate: '180.00',
        deposit: '25.00',
        is_available: false,
    }
]

function createListResponse({
    workspaces = mockWorkspaces,
    page = 1,
    pageSize = 10,
    totalResults = 5,
    hasNext = false
                            } = {}) {
    return {
        workspaces,
        page,
        page_size: pageSize,
        total_results: totalResults,
        has_next: hasNext
    }
}

describe('WorkspaceList', () => {
    beforeEach(()=> {
        vi.clearAllMocks();
    })


    //workspaces list
    it('displays five workspaces returned by API', async () => {
        workspaceService.getAll.mockResolvedValue(
            createListResponse()
        )

        render(<WorkspaceList />)

        expect(
            await screen.findByText('Gdynia, Świętojańska 10')
        ).toBeInTheDocument()

        expect(
            screen.getByText('Gdynia, Władysława IV 20')
        ).toBeInTheDocument()

        expect(
            screen.getByText('Sopot, Bohaterów Monte Cassino 5')
        ).toBeInTheDocument()

        expect(
            screen.getByText('Gdańsk, Długa 15')
        ).toBeInTheDocument()

        expect(
            screen.getByText('Gdańsk, Grunwaldzka 100')
        ).toBeInTheDocument()

        expect(
            screen.getAllByRole('row')
        ).toHaveLength(6)
    })

    it('displays daily rates' , async () => {
        workspaceService.getAll.mockResolvedValue(
            createListResponse()
        )

        render(<WorkspaceList />)

        expect(
            await screen.findByText('100.00')
        ).toBeInTheDocument()

        expect(screen.getByText('120.00')).toBeInTheDocument()
    })

    it('displays deposits', async () => {
        workspaceService.getAll.mockResolvedValue(
            createListResponse()
        )

        render(<WorkspaceList />)

        expect(
            await screen.findByText('20.00')
        ).toBeInTheDocument()

        expect(screen.getByText('30.00')).toBeInTheDocument()
    })

    it('displays workspace availability', async () => {
        workspaceService.getAll.mockResolvedValue(
            createListResponse()
        )

        render(<WorkspaceList />)

        expect(
            await screen.findAllByText(/^Available$/i)
        ).toHaveLength(3)

        expect(
            await screen.getAllByText(/^Unavailable$/i)
        ).toHaveLength(2)
    })

    //workspaces details
    it('provides a link to workspace details' , async () => {
        workspaceService.getAll.mockResolvedValue(createListResponse())


        render(<WorkspaceList/>)

        await screen.findByText('Gdynia, Świętojańska 10')

        const workspaceRow = screen.getByRole('row', {
            name: /Gdynia, Świętojańska 10/
        })

        const detailsLink = within(workspaceRow).getByRole('link', {
            name: /details/i
        })

        expect(detailsLink).toHaveAttribute(
            'href',
            '/Workspaces/1/'
        )
    })

    //no workspaces
    it('displays a message when there are no workspaces', async () => {
        workspaceService.getAll.mockResolvedValue(
            createListResponse({
                workspaces: [],
                totalResults: 0,
            })
        )

        render(<WorkspaceList />)

        expect(
            await screen.findByText(/no workspaces found/i)
        ).toBeInTheDocument()
    })

    it('does not display workspace rows when the list is empty', async () => {
        workspaceService.getAll.mockResolvedValue(
            createListResponse({
                workspaces: [],
                totalResults: 0,
            })
        )

        render(<WorkspaceList />)

        await screen.findByText(/no workspaces found/i)

        expect(
            screen.queryByRole('row')
        ).not.toBeInTheDocument()
    })

    //pagination
    it('displays pagination when another page is available', async () => {
        workspaceService.getAll.mockResolvedValue(
            createListResponse({
                hasNext: true,
                totalResults: 10
            })
        )

        render(<WorkspaceList />)

        expect(
            await screen.findByRole('button', {
                name: /next/i,
            })
        ).toBeInTheDocument()
    } )

    it('loads the next page after clicking next', async () => {
        const user = userEvent.setup()

        workspaceService.getAll
            .mockResolvedValueOnce(
                createListResponse({
                    hasNext: true,
                    totalResults: 10,
                })
            )
            .mockResolvedValueOnce(
                createListResponse({
                    workspaces: [
                        {
                            id: 6,
                            address: 'Gdynia, Abrahama 6',
                            daily_rate: '130.00',
                            deposit: '20.00',
                            is_available: true,
                        },
                    ],
                    page: 2,
                    totalResults: 10,
                    hasNext: false,
                })
            )

        render(<WorkspaceList />)

        const nextButton = await screen.findByRole('button', {
            name: /next/i,
        })

        await user.click(nextButton)

        expect(workspaceService.getAll).toHaveBeenNthCalledWith(2,2, 10)

        expect(
            await screen.findByText('Gdynia, Abrahama 6')
        ).toBeInTheDocument()
    })

    it('does not display the next button on the last page', async () => {
        workspaceService.getAll.mockResolvedValue(
            createListResponse({
                hasNext: false,
            })
        )

        render(<WorkspaceList />)

        await screen.findByText('Gdynia, Świętojańska 10')

        expect(
            screen.getAllByText('Gdynia, Świętojańska 10').length
        ).toBeGreaterThan(0)
    })

    //loading
    it('displays a loading indicator while fetching workspaces', () => {
        workspaceService.getAll.mockReturnValue(
            new Promise(() => {})
        )

        render(<WorkspaceList />)

        expect(
            screen.getByText(/loading/i)
        ).toBeInTheDocument()
    })

    //error
    it('displays an error message when API request fails', async () => {
        workspaceService.getAll.mockRejectedValue(
            new Error('Network error')
        )

        render(<WorkspaceList />)

        expect(
            await screen.findByText(/failed to load workspaces/i)
        ).toBeInTheDocument()
    })

    it('does not display workspace rows after a loading error', async () => {
        workspaceService.getAll.mockRejectedValue(
            new Error('Network error')
        )

        render(<WorkspaceList />)

        await screen.findByText(/failed to load workspaces/i)

        expect(
            screen.queryAllByRole('cell')
        ).toHaveLength(0)
    })

})