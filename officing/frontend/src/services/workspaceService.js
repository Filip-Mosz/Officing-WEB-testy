import {apiRequest} from "./api.js";

const WORKSPACES_ENDPOINT = '/api/workspaces/'

export function getAll(){
    return apiRequest(WORKSPACES_ENDPOINT)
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