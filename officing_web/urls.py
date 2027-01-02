"""
URL configuration for officing_web project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from officing_web.workspaces.api_views import (
    WorkspaceListCreateView,
    WorkspaceDetailView,
)
from officing_web.views import (
    workspace_list_page,
    workspace_details_page,
)
from officing_web.workspaces.views import workspace_create_page

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        "api/workspaces/",
        WorkspaceListCreateView.as_view(),
        name="workspace-list-create",
    ),

    path(
        "api/workspaces/<int:workspace_id>/",
        WorkspaceDetailView.as_view(),
        name="workspace-detail",
    ),

    path(
        "Workspaces/",
        workspace_list_page,
        name="workspace-list-page",
    ),

    path(
        "Workspaces/<int:workspace_id>/",
        workspace_details_page,
        name="workspace-details-page",
    ),

    path(
        "Workspaces/create/",
        workspace_create_page,
        name="workspace-create",
),
]
