import { useEffect, useState } from 'react'
import { getById } from '../../services/workspaceService.js'

function WorkspaceDetails({ workspaceId }) {
    const [workspace, setWorkspace] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    useEffect(() => {
        let isActive = true

        async function loadWorkspace() {
            setLoading(true)
            setError(null)

            try {
                const response = await getById(workspaceId)

                if (isActive) {
                    setWorkspace(response)
                }
            }
            catch (requestError) {
                if (isActive) {
                    setWorkspace(null)

                    if (requestError.status === 404) {
                        setError('Workspace not found.')
                    } else {
                        setError('Failed to load workspace.')
                    }
                }
            }
            finally {
                if (isActive) {
                    setLoading(false)
                }
            }
        }

        loadWorkspace()

        return () => {
            isActive = false
        }
    }, [workspaceId])

    if (loading) {
        return <p role="status">Loading workspace...</p>
    }

    if (error) {
        return <p role="alert">{error}</p>
    }

    if (!workspace) {
        return <p role="alert">Workspace not found.</p>
    }

    return (
        <section>
            <h1>Workspace details</h1>

            <dl>
                <dt>Address</dt>
                <dd>{workspace.address}</dd>

                <dt>Daily rate</dt>
                <dd>{workspace.daily_rate}</dd>

                <dt>Deposit</dt>
                <dd>{workspace.deposit}</dd>

                <dt>Availability</dt>
                <dd>
                    {workspace.is_available
                        ? 'Available'
                        : 'Unavailable'}
                </dd>

                {workspace.owner && (
                    <>
                        <dt>Owner</dt>
                        <dd>{workspace.owner.name}</dd>
                    </>
                )}
            </dl>

            <a href="/Workspaces/">Back to workspaces</a>
        </section>
    )

}

export default WorkspaceDetails