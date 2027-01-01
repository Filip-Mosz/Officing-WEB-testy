from django.http import JsonResponse
from django.shortcuts import render

def hello(request):
    return JsonResponse({
        'Message': 'Officing says hello'
    })

def workspace_list_page(request):
    return render(
        request,
        "workspaces/list.html",
        {
            "page": "workspace-list",
        },
    )


def workspace_details_page(request, workspace_id):
    return render(
        request,
        "workspaces/details.html",
        {
            "page": "workspace-details",
            "workspace_id": workspace_id,
        },
    )
