from django.http import JsonResponse
from django.shortcuts import render

def hello(request):
    return JsonResponse({
        'Message': 'Officing says hello'
    })

def workspace_create_page(request):
    return render(request, "workspaces/create.html")