import {useEffect, useState } from 'react'
import { getAll } from '../../services/workspaceService.js'

const PAGE_SIZE = 10

function WorkplaceList() {
 const [workspaces, setWorkspaces] = useState([]);
 const [page, setPage] = useState(1);
 const [hasNext, setHasNext] = useState(false);
 const [loading, setLoading] = useState(true);
 const [error, setError] = useState(null);

    useEffect( () => {
        let isActive = true;

        async function loadWorkspaces() {
            setLoading(true);
            setError(null);

            try{
                const response = await getAll(page, PAGE_SIZE);

                if (isActive){
                    setWorkspaces(response.workspaces);
                    setHasNext(response.has_next);
                }
            }
            catch {
                if (isActive){
                    setError('Failed to load workspaces.');
                    setWorkspaces([]);
                }
            }
            finally {
                if (isActive){
                    setLoading(false);
                }
            }
        }

        loadWorkspaces();

        return () => {isActive = false}
    }, [page])

    if (loading) {return <p role="status">Loading workspaces...</p>}
    if (error) {return <p role="alert">{error}</p>}
    if (workspaces.length === 0) {return <p>No workspaces found.</p>}

    return (
        <section>
            <h1>Workspaces</h1>

            <table>
                <thead>
                <tr>
                    <th>Address</th>
                    <th>Daily rate</th>
                    <th>Deposit</th>
                    <th>Availability</th>
                    <th>Details</th>
                </tr>
                </thead>

                <tbody>
                {workspaces.map((workspace) => (
                    <tr key={workspace.id}>
                        <td>{workspace.address}</td>
                        <td>{workspace.daily_rate}</td>
                        <td>{workspace.deposit}</td>
                        <td>
                            {workspace.is_available
                                ? 'Available'
                                : 'Unavailable'}
                        </td>
                        <td>
                            <a href={`/Workspaces/${workspace.id}/`}>
                                Details
                            </a>
                        </td>
                    </tr>
                ))}
                </tbody>
            </table>

            <nav aria-label="Workspace pagination">
                {page > 1 && (
                    <button
                        type="button"
                        onClick={() => setPage((currentPage) => currentPage - 1)}
                    >
                        Previous
                    </button>
                )}

                {hasNext && (
                    <button
                        type="button"
                        onClick={() => setPage((currentPage) => currentPage + 1)}
                    >
                        Next
                    </button>
                )}
            </nav>
        </section>
    )
}

export default WorkplaceList