import { useState } from 'react'
import { create } from '../../services/workspaceService.js'
import { navigateTo } from '../../services/navigation.js'

const initialFormData = {
    city: '',
    street: '',
    street_number: '',
    postal_code: '',
    daily_rate: '',
    deposit: '',
    owner_id: '',
}

function getBackendError(error) {
    return (
        error?.data?.error?.details ||
        error?.data?.error?.message ||
        error?.message ||
        'An error occurred while creating the workspace.'
    )
}

function WorkspaceForm() {
    const [formData, setFormData] = useState(initialFormData)
    const [errors, setErrors] = useState({})
    const [serverError, setServerError] = useState('')
    const [successMessage, setSuccessMessage] = useState('')
    const [isSubmitting, setIsSubmitting] = useState(false)

    function handleChange(event) {
        const { name, value } = event.target

        setFormData((currentData) => ({
            ...currentData,
            [name]: value,
        }))

        setErrors((currentErrors) => ({
            ...currentErrors,
            [name]: '',
        }))

        setServerError('')
        setSuccessMessage('')
    }

    function validateForm() {
        const newErrors = {}

        if (!formData.city.trim()) {
            newErrors.city = 'City is required.'
        }

        if (!formData.street.trim()) {
            newErrors.street = 'Street is required.'
        }

        if (!formData.street_number.trim()) {
            newErrors.street_number = 'Street number is required.'
        }

        if (!/^\d{2}-\d{3}$/.test(formData.postal_code)) {
            newErrors.postal_code =
                'Postal code must have format NN-NNN.'
        }

        if (
            formData.daily_rate === '' ||
            Number(formData.daily_rate) <= 0 ||
            !Number.isFinite(Number(formData.daily_rate))
        ) {
            newErrors.daily_rate =
                'Daily rate must be greater than zero.'
        }

        if (
            formData.deposit !== '' &&
            (
                !Number.isFinite(Number(formData.deposit)) ||
                Number(formData.deposit) < 0
            )
        ) {
            newErrors.deposit = 'Deposit cannot be negative.'
        }

        if (
            !/^[1-9]\d*$/.test(formData.owner_id)
        ) {
            newErrors.owner_id = 'Enter a valid Owner ID.'
        }

        setErrors(newErrors)

        return Object.keys(newErrors).length === 0
    }

    async function handleSubmit(event) {
        event.preventDefault()

        setServerError('')
        setSuccessMessage('')

        if (!validateForm()) {
            return
        }

        const workspaceData = {
            city: formData.city.trim(),
            street: formData.street.trim(),
            street_number: formData.street_number.trim(),
            postal_code: formData.postal_code.trim(),
            daily_rate: Number(formData.daily_rate).toFixed(2),
            deposit: (
                formData.deposit === ''
                    ? '0'
                    : formData.deposit
            ),
            owner_id: Number(formData.owner_id),
        }

        workspaceData.deposit = Number(
            workspaceData.deposit
        ).toFixed(2)

        setIsSubmitting(true)

        try {
            const createdWorkspace = await create(workspaceData)

            setSuccessMessage('Workspace created successfully.')
            setFormData(initialFormData)
            setErrors({})

            navigateTo(`/Workspaces/${createdWorkspace.id}/`)
        } catch (error) {
            setServerError(getBackendError(error))
        } finally {
            setIsSubmitting(false)
        }
    }

    return (
        <section>
            <h1>Create workspace</h1>

            <form onSubmit={handleSubmit} noValidate>
                <div>
                    <label htmlFor="city">City</label>
                    <input
                        id="city"
                        name="city"
                        type="text"
                        value={formData.city}
                        onChange={handleChange}
                    />
                    {errors.city && (
                        <p role="alert">{errors.city}</p>
                    )}
                </div>

                <div>
                    <label htmlFor="street">Street</label>
                    <input
                        id="street"
                        name="street"
                        type="text"
                        value={formData.street}
                        onChange={handleChange}
                    />
                    {errors.street && (
                        <p role="alert">{errors.street}</p>
                    )}
                </div>

                <div>
                    <label htmlFor="street_number">
                        Street Number
                    </label>
                    <input
                        id="street_number"
                        name="street_number"
                        type="text"
                        value={formData.street_number}
                        onChange={handleChange}
                    />
                    {errors.street_number && (
                        <p role="alert">{errors.street_number}</p>
                    )}
                </div>

                <div>
                    <label htmlFor="postal_code">Postal Code</label>
                    <input
                        id="postal_code"
                        name="postal_code"
                        type="text"
                        placeholder="81-001"
                        value={formData.postal_code}
                        onChange={handleChange}
                    />
                    {errors.postal_code && (
                        <p role="alert">{errors.postal_code}</p>
                    )}
                </div>

                <div>
                    <label htmlFor="daily_rate">Daily Rate</label>
                    <input
                        id="daily_rate"
                        name="daily_rate"
                        type="number"
                        min="0.01"
                        step="0.01"
                        value={formData.daily_rate}
                        onChange={handleChange}
                    />
                    {errors.daily_rate && (
                        <p role="alert">{errors.daily_rate}</p>
                    )}
                </div>

                <div>
                    <label htmlFor="deposit">Deposit</label>
                    <input
                        id="deposit"
                        name="deposit"
                        type="number"
                        min="0"
                        step="0.01"
                        value={formData.deposit}
                        onChange={handleChange}
                    />
                    {errors.deposit && (
                        <p role="alert">{errors.deposit}</p>
                    )}
                </div>

                <div>
                    <label htmlFor="owner_id">Owner ID</label>
                    <input
                        id="owner_id"
                        name="owner_id"
                        type="number"
                        min="1"
                        step="1"
                        value={formData.owner_id}
                        onChange={handleChange}
                    />
                    {errors.owner_id && (
                        <p role="alert">{errors.owner_id}</p>
                    )}
                </div>

                {serverError && (
                    <p role="alert">{serverError}</p>
                )}

                {successMessage && (
                    <p role="status">{successMessage}</p>
                )}

                <button
                    type="submit"
                    disabled={isSubmitting}
                >
                    {isSubmitting
                        ? 'Creating...'
                        : 'Create Workspace'}
                </button>
            </form>
        </section>
    )
}

export default WorkspaceForm