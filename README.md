# VetTest 🐾

Sistema de gestión veterinaria con panel web (Django Templates), API REST (FastAPI) y almacenamiento cloud en Google Drive.

---

## Características

- **CRUD completo** de dueños y mascotas con formulario inteligente (seleccionar dueño existente o crear uno nuevo inline)
- **Registros clínicos** con diagnóstico, tratamiento, notas y adjuntos PDF
- **Dashboard** con resumen de mascotas, dueños y últimos registros
- **API REST** documentada con Swagger en `/docs`
- **Almacenamiento en Google Drive** con carpeta propia por mascota (`pets/{nombre}/`, `records/{nombre}/`)
- **Fallback local** desactivando Google Drive usa `media/`
- **Datos sintéticos** para desarrollo vía `seed_data.py`
- **Pre-commit hooks** con Ruff (lint + format automático)
- **37 tests** con pytest (cobertura >80%)

---

## Stack tecnológico

| Lenguaje | Herramientas |
|----------|-------------|
| ![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python) | Django 5, FastAPI, Uvicorn, Pydantic |
| ![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite) | Base por defecto (PostgreSQL listo vía psycopg2) |
| ![Google Drive](https://img.shields.io/badge/Google_Drive-4285F4?logo=google-drive) | google-api-python-client, google-auth-oauthlib |
| ![Ruff](https://img.shields.io/badge/Ruff-D7FF64?logo=ruff) | Linter + formatter |
| ![pytest](https://img.shields.io/badge/pytest-0A9EDC?logo=pytest) | Tests con pytest-django + pytest-mock |
| ![pre-commit](https://img.shields.io/badge/pre--commit-FAB040?logo=pre-commit) | Hooks de git |

---

## Estructura del proyecto

```
vet_test/
├── clinical_records/          # App de registros clínicos
│   ├── models.py              #   ClinicalRecord (diagnóstico, tratamiento, adjunto)
│   ├── forms.py
│   └── migrations/
├── google_drive_storage/      # App de almacenamiento cloud
│   ├── storage.py             #   GoogleDriveStorage + _ensure_path + proxy view
│   └── management/commands/   #   setup_google_drive
├── owners/                    # App de dueños
│   ├── models.py              #   Owner (nombre, teléfono, email, dirección)
│   └── migrations/
├── pets/                      # App de mascotas
│   ├── models.py              #   Pet (nombre, especie, raza, edad, peso, foto)
│   ├── forms.py               #   PetForm con dueño dinámico
│   ├── views.py               #   CRUD views
│   └── migrations/
├── templates/                 # Templates Django (Bootstrap)
│   ├── dashboard.html
│   ├── registration/login.html
│   └── pets/
├── vet_test/                  # Configuración del proyecto
│   ├── api.py                 #   FastAPI router (endpoints /api/v1/)
│   ├── asgi.py                #   Punto de entrada ASGI (FastAPI para /api/, Django para el resto)
│   ├── settings.py            #   Settings con toggle USE_GOOGLE_DRIVE
│   └── urls.py                #   URLs Django + proxy Google Drive
├── .env.example               # Variables de entorno de ejemplo
├── .pre-commit-config.yaml    # Ruff lint + format automático
├── Makefile                   # Comandos shortcuts
├── pyproject.toml             # Dependencias y tool config
├── seed_data.py               # Población de datos sintéticos
├── tests.py                   # 37 tests
└── credentials.txt            # Credenciales del admin por defecto
```

---

## Instalación y despliegue

### Requisitos previos

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (gestor de paquetes)

### Paso a paso

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/vet_test.git
cd vet_test

# 2. Instalar dependencias
make install

# 3. Configurar variables de entorno
cp .env.example .env
# Editar SECRET_KEY, DEBUG, etc. según sea necesario

# 4. Ejecutar migraciones
make migrate

# 5. Poblar datos de prueba (opcional)
uv run python seed_data.py

# 6. Iniciar servidor de desarrollo
make run
```

Abrir **http://localhost:8000** e iniciar sesión con:

| Usuario | Contraseña |
|---------|-----------|
| `admin` | `admin` |

---

## API REST

La documentación interactiva (Swagger) está disponible en **http://localhost:8000/docs**.

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/api/v1/pets/` | Listar todas las mascotas |
| `POST` | `/api/v1/pets/` | Crear una mascota |
| `GET` | `/api/v1/pets/{id}/records/` | Obtener registros clínicos de una mascota |
| `POST` | `/api/v1/pets/{id}/records/` | Crear un registro clínico |

Ejemplo de creación de mascota vía API:

```bash
curl -X POST http://localhost:8000/api/v1/pets/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Rex", "species": "dog", "owner_id": 1}'
```

---

## Google Drive (opcional)

VetTest puede almacenar fotos y PDFs directamente en tu Google Drive personal.

### Configuración

```bash
# 1. Crear un proyecto en https://console.cloud.google.com
# 2. Habilitar Google Drive API
# 3. Crear credenciales OAuth 2.0 (tipo "Desktop app")
# 4. Colocar los valores en .env:

USE_GOOGLE_DRIVE=True
GOOGLE_DRIVE_CLIENT_ID=tu-client-id.apps.googleusercontent.com
GOOGLE_DRIVE_CLIENT_SECRET=tu-client-secret

# 5. Ejecutar el setup interactivo
make setup-gdrive
```

Esto autenticará la aplicación y creará la carpeta `VetTest/` en tu Drive con subcarpetas por mascota:

```
VetTest/
├── pets/
│   ├── Rex/
│   │   └── foto.jpg
│   └── Luna/
│       └── foto.jpg
└── records/
    ├── Rex/
    │   └── vacuna.pdf
    └── Luna/
        └── analisis.pdf
```

> **Sin Google Drive:** con `USE_GOOGLE_DRIVE=False` (valor por defecto) los archivos se guardan localmente en `media/`.

---

## Testing

```bash
make test        # Ejecuta los 37 tests
make lint        # Ruff check
```

O directamente:

```bash
uv run pytest -v
uv run ruff check .
```

---

## Comandos Makefile

| Comando | Descripción |
|---------|-------------|
| `make install` | Instalar dependencias con `uv sync` |
| `make migrate` | Ejecutar `makemigrations` + `migrate` |
| `make run` | Iniciar servidor en `http://0.0.0.0:8000` |
| `make test` | Ejecutar tests con pytest |
| `make lint` | Ejecutar Ruff linter |
| `make setup-gdrive` | Autenticar Google Drive |
| `make install-hooks` | Instalar pre-commit hooks |
| `make clean` | Limpiar entorno virtual, cachés y base de datos |

---

## Licencia

Distribuido bajo licencia MIT. Consulta el archivo `LICENSE` para más información.
