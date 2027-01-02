import { useEffect, useState, useCallback } from 'react'
import { getById, update, deleteWorkspace } from '../../services/workspaceService.js'
import { navigateTo } from '../../services/navigation.js'

function WorkspaceDetails({ workspaceId }) {
    const [workspace, setWorkspace] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)
    const [isEditing, setIsEditing] = useState(false)
    const [isSaving, setIsSaving] = useState(false)
    const [isDeleting, setIsDeleting] = useState(false)
    const [formData, setFormData] = useState({
        daily_rate: '',
        is_available: true,
    })
    const [formError, setFormError] = useState(null)
    const [formErrors, setFormErrors] = useState({})

    const loadWorkspace = useCallback(async () => {
        setLoading(true)
        setError(null)

        try {
            const response = await getById(workspaceId)

            setWorkspace(response)

            setFormData({
                daily_rate: response.daily_rate,
                is_available: response.is_available,
            })
        }
        catch (requestError) {
            setWorkspace(null)

            if (requestError.status === 404) {
                setError('Workspace not found.')
            } else {
                setError('Failed to load workspace.')
            }
        }
        finally {
            setLoading(false)
        }
    }, [workspaceId])

    useEffect(() => {
        let isActive = true

        async function fetchWorkspace() {
            setLoading(true)
            setError(null)

            try {
                const response = await getById(workspaceId)

                if (isActive) {
                    setWorkspace(response)

                    setFormData({
                        daily_rate: response.daily_rate,
                        is_available: response.is_available,
                    })
                }
            }
            catch (requestError) {
                if (isActive) {
                    setWorkspace(null)
                    setError(
                        requestError.status === 404
                            ? 'Workspace not found.'
                            : 'Failed to load workspace.'
                    )
                }
            }
            finally {
                if (isActive) {
                    setLoading(false)
                }
            }
        }

        fetchWorkspace()

        return () => {
            isActive = false
        }
    }, [workspaceId])


    function handleChange(event) {
        const { name, value, type, checked } = event.target

        setFormData(previous => ({
            ...previous,
            [name]: type === 'checkbox' ? checked : value,
        }))
    }


    function validateForm() {
        const errors = {}

        const dailyRate = Number(formData.daily_rate)

        if (
            formData.daily_rate === '' ||
            !Number.isFinite(dailyRate) ||
            dailyRate <= 0 ||
            dailyRate > 10000
        ) {
            errors.daily_rate =
                'Daily rate must be between 0.01 and 10000.'
        }

        setFormErrors(errors)

        return Object.keys(errors).length === 0

    }


    function handleEdit() {

        setFormData({
            daily_rate: workspace.daily_rate,
            is_available: workspace.is_available,
        })

        setFormErrors({})
        setFormError(null)

        setIsEditing(true)
    }


    function handleCancelEdit() {
        setFormData({
            daily_rate: workspace.daily_rate,
            is_available: workspace.is_available,
        })

        setFormErrors({})
        setFormError(null)

        setIsEditing(false)

    }


    async function handleSubmit(event) {

        event.preventDefault()

        setFormError(null)

        if (!validateForm()) {
            return
        }

        setIsSaving(true)

        try {
            await update(workspaceId, {
                daily_rate: Number(
                    formData.daily_rate
                ).toFixed(2),

                is_available: formData.is_available,
            })

            await loadWorkspace()

            setIsEditing(false)

        } catch (requestError) {
            if (requestError.status === 403) {
                setFormError(
                    'You do not have permission to update this workspace.'
                )
            } else {
                setFormError(
                    requestError.message ||
                    'Failed to update workspace.'
                )
            }
        } finally {
            setIsSaving(false)
        }
    }

    async function handleDelete() {
        const confirmed = window.confirm(
            'Are you sure you want to delete this workspace?'
        )
        if (!confirmed) {
            return
        }
        setIsDeleting(true)

        setFormError(null)

        try {
            await deleteWorkspace(workspaceId)

            navigateTo('/Workspaces/')

        } catch (requestError) {
            if (requestError.status === 403) {

                setFormError(
                    'You do not have permission to delete this workspace.'
                )
            } else if (requestError.status === 409) {
                setFormError(
                    'Unavailable workspace cannot be deleted.'
                )
            } else {
                setFormError(
                    requestError.message ||
                    'Failed to delete workspace.'
                )
            }

        } finally {
            setIsDeleting(false)
        }
    }

    if (loading) {
        return (
            <p role="status">
                Loading workspace...
            </p>
        )
    }

    if (error) {
        return (
            <p role="alert">
                {error}
            </p>
        )
    }


    if (!workspace) {
        return (
            <p role="alert">
                Workspace not found.
            </p>
        )
    }


    return (
        <section>
            <h1>Workspace details</h1>
            <dl>
                <dt>Address</dt>
                <dd>
                    {workspace.address}
                </dd>
                <dt>Daily rate</dt>
                <dd>
                    {workspace.daily_rate}
                </dd>
                <dt>Deposit</dt>
                <dd>
                    {workspace.deposit}
                </dd>
                <dt>Availability</dt>
                <dd>
                    {workspace.is_available
                        ? 'Available'
                        : 'Unavailable'}
                </dd>
                {workspace.owner && (
                    <>
                        <dt>Owner</dt>
                        <dd>
                            {workspace.owner.name}
                        </dd>
                    </>
                )}

            </dl>
            {isEditing && (
                <section>
                    <h2>Edit workspace</h2>
                    <form
                        onSubmit={handleSubmit}
                        noValidate
                    >
                        <div>
                            <label htmlFor="daily_rate">
                                Daily rate
                            </label>
                            <input
                                id="daily_rate"
                                name="daily_rate"
                                type="number"
                                min="0.01"
                                max="10000"
                                step="0.01"
                                value={formData.daily_rate}
                                onChange={handleChange}
                            />
                            {formErrors.daily_rate && (
                                <p role="alert">
                                    {formErrors.daily_rate}
                                </p>
                            )}
                        </div>
                        <div>
                            <label htmlFor="is_available">
                                Available
                            </label>
                            <input
                                id="is_available"
                                name="is_available"
                                type="checkbox"
                                checked={formData.is_available}
                                onChange={handleChange}
                            />
                        </div>
                        {formError && (
                            <p role="alert">
                                {formError}
                            </p>
                        )}
                        <button
                            type="submit"
                            disabled={isSaving}
                        >
                            {isSaving
                                ? 'Saving...'
                                : 'Save changes'}

                        </button>
                        <button
                            type="button"
                            onClick={handleCancelEdit}
                            disabled={isSaving}
                        >
                            Cancel
                        </button>
                    </form>
                </section>
            )}
            {!isEditing && (
                <div>
                    <button
                        type="button"
                        onClick={handleEdit}
                    >
                        Edit workspace
                    </button>
                    <button
                        type="button"
                        onClick={handleDelete}
                        disabled={
                            isDeleting ||
                            !workspace.is_available
                        }
                    >
                        {isDeleting
                            ? 'Deleting...'
                            : 'Delete workspace'}

                    </button>
                </div>
            )}
            {formError && !isEditing && (
                <p role="alert">
                    {formError}
                </p>
            )}
            <a href="/Workspaces/">
                Back to workspaces
            </a>
        </section>
    )
}

export default WorkspaceDetails