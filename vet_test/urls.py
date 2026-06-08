from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from pets.views import (
    CustomLoginView,
    add_record,
    dashboard,
    pet_create,
    pet_delete,
    pet_detail,
    pet_list,
    pet_update,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", CustomLoginView.as_view(), name="login"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", dashboard, name="dashboard"),
    path("pets/", pet_list, name="pet_list"),
    path("pets/create/", pet_create, name="pet_create"),
    path("pets/<int:pk>/", pet_detail, name="pet_detail"),
    path("pets/<int:pk>/edit/", pet_update, name="pet_update"),
    path("pets/<int:pk>/delete/", pet_delete, name="pet_delete"),
    path("pets/<int:pet_pk>/records/", add_record, name="add_record"),
]

if settings.USE_GOOGLE_DRIVE:
    from google_drive_storage.storage import serve_from_drive

    urlpatterns += [
        path("drive/<file_id>/<path:file_name>", serve_from_drive, name="google_drive_serve"),
    ]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
