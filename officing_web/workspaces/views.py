import json

from django.conf import settings
from django.shortcuts import render
from django.shortcuts import get_object_or_404

from officing_web.workspaces.models import Workspace


def workspace_create_page(request):
    context = {
        "vite_dev_server": settings.DEBUG,
    }

    if not settings.DEBUG:
        manifest_path = (
            settings.BASE_DIR
            / "static"
            / "frontend"
            / ".vite"
            / "manifest.json"
        )

        with manifest_path.open(encoding="utf-8") as manifest_file:
            manifest = json.load(manifest_file)

        entry = manifest["index.html"]

        context["vite_js"] = f"frontend/{entry['file']}"
        context["vite_css"] = [
            f"frontend/{css_file}"
            for css_file in entry.get("css", [])
        ]

    return render(request, "workspaces/create.html", context)

def workspace_detail_page(request, workspace_id):
    workspace = get_object_or_404(
        Workspace,
        id=workspace_id,
        is_deleted=False,
    )

    return render(
        request,
        "workspaces/detail.html",
        {"workspace": workspace},
    )