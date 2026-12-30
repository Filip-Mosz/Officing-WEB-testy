import {apiRequest} from "./api.js";

const WORKSPACES_ENDPOINT = '/api/workspaces/'

export function getAll(page = 1, pageSize = 10) {
    const params = new URLSearchParams({
        page: String(page),
        page_size: String(pageSize),
    })

    return apiRequest(
        `${WORKSPACES_ENDPOINT}?${params.toString()}`
    )
}

export function getById(id){
    return apiRequest(`${WORKSPACES_ENDPOINT}${id}/`)
}

export function create(data){
    return apiRequest(WORKSPACES_ENDPOINT, {method: 'POST', body: data})
}

export function update(id, data){
    return apiRequest(`${WORKSPACES_ENDPOINT}${id}/`, {method: 'PATCH', body: data})
}

export function deleteWorkspace(id){
    return apiRequest(`${WORKSPACES_ENDPOINT}${id}/`, {method: 'DELETE'})
}