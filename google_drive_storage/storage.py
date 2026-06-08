import json
from pathlib import Path

from decouple import config
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.http import StreamingHttpResponse
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseUpload

SCOPES = ["https://www.googleapis.com/auth/drive.file"]
PARENT_FOLDER_NAME = "VetTest"
TOKEN_KEY = "GOOGLE_DRIVE_TOKEN"
CLIENT_ID_KEY = "GOOGLE_DRIVE_CLIENT_ID"
CLIENT_SECRET_KEY = "GOOGLE_DRIVE_CLIENT_SECRET"
FOLDER_ID_KEY = "GOOGLE_DRIVE_FOLDER_ID"

ENV_FILE = Path(settings.BASE_DIR) / ".env"


def _get_credentials():
    token_json = config(TOKEN_KEY, default="")
    if not token_json:
        return None
    try:
        creds_data = json.loads(token_json)
        creds = Credentials.from_authorized_user_info(creds_data, SCOPES)
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            _save_token_to_env(creds)
        return creds
    except Exception:
        return None


def _save_token_to_env(creds):
    token_json = creds.to_json()
    env_path = ENV_FILE
    lines = []
    found = False
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                if line.startswith(f"{TOKEN_KEY}="):
                    lines.append(f"{TOKEN_KEY}={token_json}\n")
                    found = True
                else:
                    lines.append(line)
    if not found:
        lines.append(f"{TOKEN_KEY}={token_json}\n")
    with open(env_path, "w") as f:
        f.writelines(lines)


def _get_drive_service(creds=None):
    if not creds:
        creds = _get_credentials()
        if not creds:
            return None
    return build("drive", "v3", credentials=creds)


def _ensure_folder(service):
    response = (
        service.files()
        .list(
            q=f"name='{PARENT_FOLDER_NAME}' and mimeType='application/vnd.google-apps.folder' and trashed=false",
            spaces="drive",
            fields="files(id, name)",
        )
        .execute()
    )
    folders = response.get("files", [])
    if folders:
        return folders[0]["id"]
    file_metadata = {
        "name": PARENT_FOLDER_NAME,
        "mimeType": "application/vnd.google-apps.folder",
    }
    folder = service.files().create(body=file_metadata, fields="id").execute()
    return folder["id"]


def _ensure_path(service, root_folder_id, path_parts):
    current_parent = root_folder_id
    for part in path_parts:
        query = (
            f"name='{part}' and '{current_parent}' in parents "
            f"and mimeType='application/vnd.google-apps.folder' and trashed=false"
        )
        results = service.files().list(q=query, spaces="drive", fields="files(id)").execute()
        files = results.get("files", [])
        if files:
            current_parent = files[0]["id"]
        else:
            meta = {
                "name": part,
                "mimeType": "application/vnd.google-apps.folder",
                "parents": [current_parent],
            }
            new_folder = service.files().create(body=meta, fields="id").execute()
            current_parent = new_folder["id"]
    return current_parent


def _walk_path(service, root_folder_id, path_parts):
    current_parent = root_folder_id
    for part in path_parts:
        query = (
            f"name='{part}' and '{current_parent}' in parents "
            f"and mimeType='application/vnd.google-apps.folder' and trashed=false"
        )
        results = service.files().list(q=query, spaces="drive", fields="files(id)").execute()
        files = results.get("files", [])
        if not files:
            return None
        current_parent = files[0]["id"]
    return current_parent


def _parse_name(name):
    parts = name.split("/")
    if len(parts) > 1:
        return parts[:-1], parts[-1]
    return [], parts[0]


class GoogleDriveStorage(Storage):
    def __init__(self):
        self._service = None
        self._folder_id = None

    def _get_service(self):
        if self._service is None:
            self._service = _get_drive_service()
        return self._service

    def _get_folder_id(self):
        if self._folder_id is None:
            service = self._get_service()
            if service:
                self._folder_id = _ensure_folder(service)
        return self._folder_id

    def _save(self, name, content):
        service = self._get_service()
        if not service:
            raise RuntimeError("Google Drive no está configurado. Ejecuta: python manage.py setup_google_drive")
        root_id = self._get_folder_id()
        path_parts, filename = _parse_name(name)
        parent_id = _ensure_path(service, root_id, path_parts) if path_parts else root_id
        media = MediaIoBaseUpload(
            content,
            content.content_type if hasattr(content, "content_type") else "application/octet-stream",
            resumable=True,
        )
        file_metadata = {
            "name": filename,
            "parents": [parent_id],
        }
        service.files().create(body=file_metadata, media_body=media, fields="id,name").execute()
        return name

    def url(self, name):
        service = self._get_service()
        if not service:
            return settings.MEDIA_URL + name
        try:
            root_id = self._get_folder_id()
            path_parts, filename = _parse_name(name)
            parent_id = _walk_path(service, root_id, path_parts) if path_parts else root_id
            if parent_id is None:
                return settings.MEDIA_URL + name
            results = (
                service.files()
                .list(
                    q=f"name='{filename}' and '{parent_id}' in parents and trashed=false",
                    spaces="drive",
                    fields="files(id)",
                )
                .execute()
            )
            files = results.get("files", [])
            if not files:
                return settings.MEDIA_URL + name
            file_id = files[0]["id"]
            from django.urls import reverse

            return reverse("google_drive_serve", kwargs={"file_id": file_id, "file_name": name})
        except HttpError:
            return settings.MEDIA_URL + name

    def delete(self, name):
        service = self._get_service()
        if not service:
            return
        try:
            root_id = self._get_folder_id()
            path_parts, filename = _parse_name(name)
            parent_id = _walk_path(service, root_id, path_parts) if path_parts else root_id
            if parent_id is None:
                return
            results = (
                service.files()
                .list(
                    q=f"name='{filename}' and '{parent_id}' in parents and trashed=false",
                    spaces="drive",
                    fields="files(id)",
                )
                .execute()
            )
            for file in results.get("files", []):
                service.files().delete(fileId=file["id"]).execute()
        except HttpError:
            pass

    def exists(self, name):
        service = self._get_service()
        if not service:
            return False
        try:
            root_id = self._get_folder_id()
            path_parts, filename = _parse_name(name)
            parent_id = _walk_path(service, root_id, path_parts) if path_parts else root_id
            if parent_id is None:
                return False
            results = (
                service.files()
                .list(
                    q=f"name='{filename}' and '{parent_id}' in parents and trashed=false",
                    spaces="drive",
                    fields="files(id)",
                )
                .execute()
            )
            return len(results.get("files", [])) > 0
        except HttpError:
            return False

    def listdir(self, path=""):
        service = self._get_service()
        if not service:
            return [], []
        try:
            root_id = self._get_folder_id()
            path_parts, _ = _parse_name(path) if path else ([], "")
            parent_id = _walk_path(service, root_id, path_parts) if path_parts else root_id
            if parent_id is None:
                return [], []
            results = (
                service.files()
                .list(
                    q=f"'{parent_id}' in parents and trashed=false",
                    spaces="drive",
                    fields="files(name, mimeType)",
                )
                .execute()
            )
            files = results.get("files", [])
            dirs = [f["name"] for f in files if f.get("mimeType") == "application/vnd.google-apps.folder"]
            files_list = [f["name"] for f in files if f.get("mimeType") != "application/vnd.google-apps.folder"]
            return dirs, files_list
        except HttpError:
            return [], []

    def _open(self, name, mode="rb"):
        service = self._get_service()
        if not service:
            raise FileNotFoundError(f"File {name} not found")
        try:
            root_id = self._get_folder_id()
            path_parts, filename = _parse_name(name)
            parent_id = _walk_path(service, root_id, path_parts) if path_parts else root_id
            if parent_id is None:
                raise FileNotFoundError(f"File {name} not found")
            results = (
                service.files()
                .list(
                    q=f"name='{filename}' and '{parent_id}' in parents and trashed=false",
                    spaces="drive",
                    fields="files(id)",
                )
                .execute()
            )
            files = results.get("files", [])
            if not files:
                raise FileNotFoundError(f"File {name} not found")
            file_id = files[0]["id"]
            request = service.files().get_media(fileId=file_id)
            content = request.execute()
            return ContentFile(content, name=name)
        except HttpError:
            raise FileNotFoundError(f"File {name} not found")

    def size(self, name):
        service = self._get_service()
        if not service:
            return 0
        try:
            root_id = self._get_folder_id()
            path_parts, filename = _parse_name(name)
            parent_id = _walk_path(service, root_id, path_parts) if path_parts else root_id
            if parent_id is None:
                return 0
            results = (
                service.files()
                .list(
                    q=f"name='{filename}' and '{parent_id}' in parents and trashed=false",
                    spaces="drive",
                    fields="files(id, size)",
                )
                .execute()
            )
            files = results.get("files", [])
            if files:
                return int(files[0].get("size", 0))
            return 0
        except HttpError:
            return 0


def serve_from_drive(request, file_id, file_name):
    service = _get_drive_service()
    if not service:
        from django.http import Http404

        raise Http404("Google Drive no configurado")
    try:
        request = service.files().get_media(fileId=file_id)
        content = request.execute()
        content_type = "application/octet-stream"
        if file_name.endswith(".pdf"):
            content_type = "application/pdf"
        elif any(file_name.endswith(ext) for ext in (".jpg", ".jpeg", ".png", ".gif", ".webp")):
            content_type = f"image/{file_name.split('.')[-1]}"
        return StreamingHttpResponse(
            iter([content]),
            content_type=content_type,
            headers={"Content-Disposition": f'inline; filename="{file_name}"'},
        )
    except HttpError:
        from django.http import Http404

        raise Http404("Archivo no encontrado en Google Drive")
