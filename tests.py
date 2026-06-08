import pytest
from django.contrib.auth import get_user_model

from clinical_records.models import ClinicalRecord
from owners.models import Owner
from pets.models import Pet

User = get_user_model()


@pytest.fixture
def user():
    return User.objects.create_user("testuser", "test@test.com", "testpass123")


@pytest.fixture
def owner():
    return Owner.objects.create(name="Juan Pérez", phone="555-1234", email="juan@test.com")


@pytest.fixture
def pet(owner):
    return Pet.objects.create(name="Rex", species="dog", breed="Labrador", age=3, weight=25.5, owner=owner)


@pytest.mark.django_db
class TestOwnerModel:
    def test_create_owner(self):
        owner = Owner.objects.create(name="María García", phone="555-5678")
        assert owner.name == "María García"
        assert str(owner) == "María García"

    def test_owner_ordering(self):
        Owner.objects.create(name="B", phone="2")
        Owner.objects.create(name="A", phone="1")
        owners = Owner.objects.all()
        assert list(owners) == sorted(owners, key=lambda o: o.name)


@pytest.mark.django_db
class TestPetModel:
    def test_create_pet(self, owner):
        pet = Pet.objects.create(name="Luna", species="cat", breed="Siamese", age=2, weight=4.5, owner=owner)
        assert pet.name == "Luna"
        assert pet.get_species_display() == "Gato"
        assert str(pet) == "Luna (Gato)"

    def test_pet_owner_relation(self, owner, pet):
        assert pet.owner == owner
        assert list(owner.pets.all()) == [pet]

    def test_pet_ordering(self, owner):
        Pet.objects.create(name="Z", species="dog", owner=owner)
        Pet.objects.create(name="A", species="cat", owner=owner)
        pets = Pet.objects.all()
        assert list(pets) == sorted(pets, key=lambda p: p.name)


@pytest.mark.django_db
class TestClinicalRecordModel:
    def test_create_record(self, pet):
        record = ClinicalRecord.objects.create(
            pet=pet,
            diagnosis="Infección de oído",
            treatment="Antibióticos por 7 días",
        )
        assert record.diagnosis == "Infección de oído"
        assert str(record) == f"{pet.name} - {record.date}"

    def test_pet_records_relation(self, pet):
        r1 = ClinicalRecord.objects.create(pet=pet, diagnosis="Dx1")
        r2 = ClinicalRecord.objects.create(pet=pet, diagnosis="Dx2")
        assert list(pet.clinical_records.all()) == [r2, r1]

    def test_record_ordering(self, pet):
        ClinicalRecord.objects.create(pet=pet, diagnosis="Dx1")
        ClinicalRecord.objects.create(pet=pet, diagnosis="Dx2")
        records = ClinicalRecord.objects.all()
        assert list(records) == sorted(records, key=lambda r: r.date, reverse=True)


@pytest.mark.django_db
class TestPetViews:
    def test_login_required_dashboard(self, client):
        response = client.get("/")
        assert response.status_code == 302
        assert "/accounts/login/" in response.url

    def test_login_required_pet_list(self, client):
        response = client.get("/pets/")
        assert response.status_code == 302

    def test_dashboard_authenticated(self, client, user):
        client.force_login(user)
        response = client.get("/")
        assert response.status_code == 200
        assert "Dashboard" in response.content.decode()

    def test_pet_list_authenticated(self, client, user, pet):
        client.force_login(user)
        response = client.get("/pets/")
        assert response.status_code == 200
        assert "Rex" in response.content.decode()

    def test_pet_create_view(self, client, user, owner):
        client.force_login(user)
        response = client.post(
            "/pets/create/",
            {
                "name": "Nuevo",
                "species": "bird",
                "breed": "",
                "age": 1,
                "weight": 0.5,
                "owner_choice": "existing",
                "owner": owner.id,
            },
        )
        assert response.status_code == 302
        assert Pet.objects.filter(name="Nuevo").exists()

    def test_pet_create_with_new_owner(self, client, user):
        client.force_login(user)
        response = client.post(
            "/pets/create/",
            {
                "name": "MascotaNueva",
                "species": "dog",
                "breed": "Mestizo",
                "age": 2,
                "weight": 10.0,
                "owner_choice": "new",
                "new_owner_name": "Nuevo Dueño Test",
                "new_owner_phone": "555-9999",
                "new_owner_email": "nuevo@test.com",
                "new_owner_address": "Calle Test 123",
            },
        )
        assert response.status_code == 302
        assert Pet.objects.filter(name="MascotaNueva").exists()
        assert Owner.objects.filter(name="Nuevo Dueño Test").exists()

    def test_pet_search(self, client, user, owner):
        Pet.objects.create(name="Bobby", species="dog", owner=owner)
        Pet.objects.create(name="Whiskers", species="cat", owner=owner)
        client.force_login(user)
        response = client.get("/pets/?q=bob")
        assert response.status_code == 200
        content = response.content.decode()
        assert "Bobby" in content
        assert "Whiskers" not in content


from starlette.testclient import TestClient

from vet_test.asgi import fastapi_app


@pytest.fixture
def api_client():
    return TestClient(fastapi_app)


@pytest.mark.django_db(transaction=True)
class TestPetAPI:
    def test_list_pets(self, api_client, pet):
        response = api_client.get("/api/v1/pets/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "Rex"

    def test_create_pet(self, api_client, owner):
        response = api_client.post(
            "/api/v1/pets/",
            json={
                "name": "API Pet",
                "species": "cat",
                "owner_id": owner.id,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "API Pet"
        assert data["species"] == "cat"

    def test_create_pet_invalid_owner(self, api_client):
        response = api_client.post(
            "/api/v1/pets/",
            json={
                "name": "No Owner",
                "species": "dog",
                "owner_id": 999,
            },
        )
        assert response.status_code == 404

    def test_list_records(self, api_client, pet):
        ClinicalRecord.objects.create(pet=pet, diagnosis="Test Dx")
        response = api_client.get(f"/api/v1/pets/{pet.id}/records/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["diagnosis"] == "Test Dx"

    def test_list_records_invalid_pet(self, api_client):
        response = api_client.get("/api/v1/pets/999/records/")
        assert response.status_code == 404


@pytest.mark.django_db
class TestGoogleDriveStorage:
    def test_storage_not_configured_raises_error(self, mocker):
        mocker.patch("google_drive_storage.storage._get_drive_service", return_value=None)
        from google_drive_storage.storage import GoogleDriveStorage

        storage = GoogleDriveStorage()
        from django.core.files.base import ContentFile

        with pytest.raises(RuntimeError, match="Google Drive no está configurado"):
            storage._save("test.txt", ContentFile(b"test"))

    def test_storage_default_url_fallback(self, mocker):
        mocker.patch("google_drive_storage.storage._get_drive_service", return_value=None)
        from google_drive_storage.storage import GoogleDriveStorage

        storage = GoogleDriveStorage()
        url = storage.url("test.txt")
        assert url == "/media/test.txt"

    def test_ensure_folder_creates_folder(self, mocker):
        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": []}
        files_mock.create.return_value.execute.return_value = {"id": "new_folder_id_123"}

        from google_drive_storage.storage import _ensure_folder

        folder_id = _ensure_folder(mock_service)
        assert folder_id == "new_folder_id_123"
        files_mock.create.assert_called_once_with(
            body={"name": "VetTest", "mimeType": "application/vnd.google-apps.folder"},
            fields="id",
        )

    def test_ensure_folder_returns_existing(self, mocker):
        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": [{"id": "existing_folder", "name": "VetTest"}]}

        from google_drive_storage.storage import _ensure_folder

        folder_id = _ensure_folder(mock_service)
        assert folder_id == "existing_folder"
        files_mock.create.assert_not_called()

    def test_storage_save_with_mocked_service(self, mocker):
        mocker.patch("google_drive_storage.storage._get_drive_service")
        from google_drive_storage.storage import _get_drive_service

        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": [{"id": "folder_123", "name": "VetTest"}]}
        files_mock.create.return_value.execute.return_value = {"id": "file_456", "name": "test.txt"}
        _get_drive_service.return_value = mock_service

        from google_drive_storage.storage import GoogleDriveStorage

        storage = GoogleDriveStorage()
        from django.core.files.base import ContentFile

        result = storage._save("test.txt", ContentFile(b"hello world"))
        assert result == "test.txt"
        files_mock.create.assert_called_once()

    def test_storage_exists_with_mocked_service(self, mocker):
        mocker.patch("google_drive_storage.storage._get_drive_service")
        from google_drive_storage.storage import _get_drive_service

        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": [{"id": "folder_123"}]}
        _get_drive_service.return_value = mock_service

        from google_drive_storage.storage import GoogleDriveStorage

        storage = GoogleDriveStorage()

        files_mock.list().execute.return_value = {"files": [{"id": "file_789"}]}
        assert storage.exists("test.txt") is True

        files_mock.list().execute.return_value = {"files": []}
        assert storage.exists("nonexistent.txt") is False

    def test_storage_delete_with_mocked_service(self, mocker):
        mocker.patch("google_drive_storage.storage._get_drive_service")
        from google_drive_storage.storage import _get_drive_service

        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": [{"id": "folder_123"}]}
        _get_drive_service.return_value = mock_service

        from google_drive_storage.storage import GoogleDriveStorage

        storage = GoogleDriveStorage()

        files_mock.list().execute.return_value = {"files": [{"id": "file_to_delete"}]}
        storage.delete("test.txt")
        files_mock.delete.assert_called_once_with(fileId="file_to_delete")

    def test_setup_command_shows_instructions_when_no_credentials(self, mocker):
        from io import StringIO

        from django.core.management import call_command

        mocker.patch(
            "google_drive_storage.management.commands.setup_google_drive.config",
            side_effect=lambda key, default="": (
                "" if key in ("GOOGLE_DRIVE_CLIENT_ID", "GOOGLE_DRIVE_CLIENT_SECRET", "GOOGLE_DRIVE_TOKEN") else default
            ),
        )
        out = StringIO()
        call_command("setup_google_drive", stdout=out)
        output = out.getvalue()
        assert "Google Drive no está configurado" in output
        assert "GOOGLE_DRIVE_CLIENT_ID" in output

    def test_setup_command_says_already_authenticated(self, mocker):
        from io import StringIO

        from django.core.management import call_command

        mocker.patch(
            "google_drive_storage.management.commands.setup_google_drive.config",
            side_effect=lambda key, default="": {
                "GOOGLE_DRIVE_CLIENT_ID": "test-client-id",
                "GOOGLE_DRIVE_CLIENT_SECRET": "test-secret",
                "GOOGLE_DRIVE_TOKEN": '{"token": "fake", "refresh_token": "fake", "token_uri": "https://oauth2.googleapis.com/token", "client_id": "test", "client_secret": "test", "scopes": ["https://www.googleapis.com/auth/drive.file"]}',
            }.get(key, default),
        )
        mocker.patch("google_auth_oauthlib.flow.InstalledAppFlow.from_client_config")
        from google.oauth2.credentials import Credentials

        mocker.patch.object(Credentials, "valid", new_callable=mocker.PropertyMock, return_value=True)

        out = StringIO()
        call_command("setup_google_drive", stdout=out)
        output = out.getvalue()
        assert "Google Drive ya está autenticado" in output


@pytest.mark.django_db
class TestStorageNestedPaths:
    def test_ensure_path_creates_folders(self, mocker):
        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": []}
        files_mock.create.return_value.execute.return_value = {"id": "new_folder"}

        from google_drive_storage.storage import _ensure_path

        folder_id = _ensure_path(mock_service, "root123", ["pets", "Rex"])
        assert folder_id == "new_folder"
        assert files_mock.create.call_count == 2

    def test_ensure_path_uses_existing(self, mocker):
        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.side_effect = [
            {"files": [{"id": "existing_pets_folder"}]},
            {"files": []},
        ]
        files_mock.create.return_value.execute.return_value = {"id": "new_rex_folder"}

        from google_drive_storage.storage import _ensure_path

        folder_id = _ensure_path(mock_service, "root123", ["pets", "Rex"])
        assert folder_id == "new_rex_folder"
        assert files_mock.create.call_count == 1

    def test_walk_path_returns_none_when_missing(self, mocker):
        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": []}

        from google_drive_storage.storage import _walk_path

        result = _walk_path(mock_service, "root123", ["pets", "Rex"])
        assert result is None

    def test_parse_name_splits_path(self):
        from google_drive_storage.storage import _parse_name

        assert _parse_name("pets/Rex/photo.jpg") == (["pets", "Rex"], "photo.jpg")
        assert _parse_name("test.txt") == ([], "test.txt")

    def test_storage_save_nested_path(self, mocker):
        mocker.patch("google_drive_storage.storage._get_drive_service")
        from google_drive_storage.storage import _get_drive_service

        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": []}
        files_mock.create.return_value.execute.return_value = {"id": "some_id"}
        _get_drive_service.return_value = mock_service

        from google_drive_storage.storage import GoogleDriveStorage

        storage = GoogleDriveStorage()
        from django.core.files.base import ContentFile

        result = storage._save("pets/Rex/photo.jpg", ContentFile(b"data"))
        assert result == "pets/Rex/photo.jpg"

    def test_storage_url_nested_path_fallback(self, mocker):
        mocker.patch("google_drive_storage.storage._get_drive_service")
        from google_drive_storage.storage import _get_drive_service

        mock_service = mocker.MagicMock()
        files_mock = mock_service.files.return_value
        files_mock.list().execute.return_value = {"files": []}
        _get_drive_service.return_value = mock_service

        from google_drive_storage.storage import GoogleDriveStorage

        storage = GoogleDriveStorage()
        url = storage.url("pets/Rex/nonexistent.jpg")
        assert url == "/media/pets/Rex/nonexistent.jpg"


@pytest.mark.django_db
class TestUploadToCallables:
    def test_pet_photo_path(self, owner):
        pet = Pet(name="Rex", species="dog", owner=owner)
        from pets.models import pet_photo_path

        path = pet_photo_path(pet, "foto.jpg")
        assert path == "pets/Rex/foto.jpg"

    def test_record_file_path(self, owner):
        pet = Pet.objects.create(name="Luna", species="cat", owner=owner)
        from clinical_records.models import record_file_path

        record = ClinicalRecord(pet=pet, diagnosis="Test")
        path = record_file_path(record, "vacuna.pdf")
        assert path == "records/Luna/vacuna.pdf"
