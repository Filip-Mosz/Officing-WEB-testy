import WorkspaceList from './components/workspaces/WorkspaceList.jsx'
import WorkspaceDetails from './components/workspaces/WorkspaceDetails.jsx'

function App({ page, workspaceId }) {
  if (page === 'workspace-list') {
    return <WorkspaceList />
  }

  if (page === 'workspace-details') {
    return (
        <WorkspaceDetails
            workspaceId={workspaceId}
        />
    )
  }

  return <p role="alert">Unknown page.</p>
}

export default App