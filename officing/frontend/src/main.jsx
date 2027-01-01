import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

const rootElement = document.getElementById('root')

if (rootElement) {
    const page = rootElement.dataset.page
    const workspaceId = rootElement.dataset.workspaceId

    ReactDOM.createRoot(rootElement).render(
        <React.StrictMode>
            <App
                page={page}
                workspaceId={workspaceId}
            />
        </React.StrictMode>,
    )
}
