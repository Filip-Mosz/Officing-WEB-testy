import {ApiError} from "./apiErrors.js";

function getCsrfToken() {
    if (typeof document === 'undefined'){
        return null;
    }

    const csrfCookie = document.cookie
        .split('; ')
        .find((cookie) => cookie.startsWith('csrftoken='))

    if (!csrfCookie){
        return null;
    }

    return decodeURIComponent(csrfCookie.split('=').slice(1).join('='))
}

function getErrorMessage(data, status){
    if (data && typeof data === 'object'){
        if (typeof data.detail === 'string'){
            return data.detail;
        }

        if (typeof data.message === 'string'){
            return data.message;
        }
    }

    return `Request failed with status ${status}`;
}

export async function apiRequest(url, options = {}){
    const method = (options.method || 'GET').toUpperCase();
    const headers = {...options.headers};

    const requestOptions = {
        ...options,
        method,
        credentials: 'same-origin',
        headers,
    }

    if (options.body !== undefined){
        if (
            typeof options.body === 'string' ||
            options.body instanceof FormData
        ){
            requestOptions.body = options.body;
        }
        else{
            headers['Content-Type'] = 'application/json';
            requestOptions.body = JSON.stringify(options.body);
        }
    }

    const safeMethods = ['GET', 'HEAD', 'OPTIONS']

    if (!safeMethods.includes(method)){
        const csrfToken = getCsrfToken()

        if(csrfToken){
            headers['X-CSRFToken'] = csrfToken;
        }
    }

    const response = await fetch(url, requestOptions);

    if(response.status === 204){
        return null;
    }

    let responseData = null;

    try{
        responseData = await response.json();
    }
    catch{
        //block cannot be empty, so it's not
    }

    if (!response.ok){
        throw new ApiError(
            getErrorMessage(responseData, response.status),
            response.status,
            responseData
        )
    }

    return responseData;
}