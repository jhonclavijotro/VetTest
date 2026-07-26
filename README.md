<div align="center">

# 🐾 VET-LAB Ana
### *Sistema Empresarial de Gestión de Laboratorio Clínico Veterinario*

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.0-092E20?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-24.0+-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![HTMX](https://img.shields.io/badge/HTMX-1.9.10-3366CC?style=for-the-badge&logo=htmx&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

<p align="center">
  <b>Trazabilidad QR de Muestras</b> • <b>Workflows Reactivos HTMX</b> • <b>Despliegue Local Permanente</b> • <b>Respaldos Automatizados</b>
</p>

</div>

---

## 📖 Descripción General

**VET-LAB Ana** es una plataforma web integral diseñada para la automatización operativa, control de muestras clínicas y gestión administrativa en laboratorios diagnósticos veterinarios. 

La plataforma combina un backend robusto en **Django 5.0** con una interfaz de usuario dinámica construida mediante **HTMX** y **Tailwind CSS**, eliminando la necesidad de frameworks SPA pesados mientras mantiene una experiencia de usuario fluida en tiempo real.

---

## 🚀 Características Core

*   🔐 **Control de Acceso Basado en Roles (RBAC):**
    *   **Administrador del Laboratorio:** Control operativo total, gestión de estados de muestras, carga de resultados firmados en PDF y tableros financieros interactivos.
    *   **Cliente del Laboratorio (Clínicas Veterinarias / Médicos):** Registro de pacientes, solicitud interactiva de exámenes y descarga de reportes oficiales.
    *   **Responsable del Paciente (Propietarios):** Portal de consulta rápida mediante código de orden e historial clínico de la mascota.
*   🏷️ **Trazabilidad mediante Códigos QR:** Generación automática de etiquetas QR con metadatos del paciente para la identificación física de tubos y muestras.
*   ⚡ **Lista de Trabajo Reactiva (HTMX):** Panel operativo que permite a los laboratoristas actualizar fases de procesamiento y subir PDFs de resultados en tiempo real sin recargar la página.
*   📊 **Dashboard Financiero y Operativo:** Gráficos ejecutivos con **Chart.js** alimentados directamente por consultas de agregación del Django ORM.
*   ☁️ **Almacenamiento en Nube:** Integración desasistida con **Google Drive** (`django-googledrive-storage`) para la sincronización de archivos media.
*   🛡️ **Estrategia de Respaldo Automatizado:** Script Bash integrado para volcados `pg_dump` comprimidos (`.sql.gz`), rotación local de 7 días y sincronización externa vía **Rclone**.

---

## 🛠️ Stack Tecnológico

| Capa | Tecnologías |
| :--- | :--- |
| **Backend** | Python 3.11, Django 5.0 (ORM, RBAC Mixins, Custom Middleware) |
| **Frontend** | Django Templates, Tailwind CSS, HTMX, Chart.js, ApexCharts |
| **Base de Datos** | PostgreSQL 15 (Producción) / SQLite (Desarrollo local) |
| **Almacenamiento** | Local Storage / Google Drive Storage API (`django-googledrive-storage`) |
| **Servidor & Proxy** | Gunicorn (WSGI Server), Nginx (Reverse Proxy & Static Files) |
| **Túnel & Exposición** | Ngrok (Túnel HTTPS seguro) |
| **Contenedores** | Docker Multi-stage Builds, Docker Compose |

---

## 📦 Instrucciones de Despliegue con Docker

### Requisitos Previos
* [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/macOS) o Docker Engine (Linux)
* Git

### Pasos para el Despliegue

1.  **Clonar el repositorio:**
    ```bash
    git clone git@github.com:jhonclavijotro/VetTest.git
    cd VetTest
    ```

2.  **Configurar Variables de Entorno:**
    Crea un archivo `.env` en la raíz del proyecto basándote en la plantilla `.env.example`:

    ```env
    # Configuración de Django
    SECRET_KEY=django-insecure-vet-lab-system-secret-key-123456789
    DEBUG=0

    # Base de Datos PostgreSQL
    DATABASE=postgres
    SQL_DATABASE=lab_db
    SQL_USER=lab_user
    SQL_PASSWORD=lab_password
    SQL_HOST=db
    SQL_PORT=5432

    # Almacenamiento Google Drive (0 = Falso, 1 = Verdadero)
    USE_GOOGLE_DRIVE=1
    GOOGLE_DRIVE_STORAGE_MEDIA_ROOT=VET-LAB-MEDIA
    GOOGLE_DRIVE_STORAGE_JSON_KEY_FILE_CONTENTS={"type": "service_account", "project_id": "...", ...}

    # Configuración de Ngrok (Opcional)
    NGROK_AUTHTOKEN=tu-token-de-ngrok-aqui
    NGROK_DOMAIN=tu-dominio-estatico.ngrok-free.dev
    ```

3.  **Iniciar los servicios:**

    *En Linux / macOS / WSL (usando Makefile):*
    ```bash
    make build
    make up
    make migrate
    make createsuperuser
    ```

    *En Windows PowerShell (Comandos directos):*
    ```powershell
    docker compose up -d --build
    docker compose exec web python manage.py migrate
    docker compose exec web python manage.py createsuperuser
    ```

4.  **Acceder a la aplicación:**
    * 🌐 **Aplicación Web Local:** `http://localhost`
    * ⚙️ **Panel Administrativo Django:** `http://localhost/admin/`
    * 🔗 **Túnel Público Ngrok:** Revisa `http://localhost:4040` o ejecuta `docker compose logs ngrok` para obtener tu enlace HTTPS.

---

## 🗄️ Respaldos y Restauración ante Desastres

El proyecto incluye un script de respaldo automatizado ubicado en [`scripts/backup.sh`](file:///d:/CODIGOS/AppAna/scripts/backup.sh) y una guía completa de infraestructura.

Para ejecutar un respaldo manual de la base de datos:
```bash
# Vía Makefile (Linux/WSL)
make backup

# O ejecutando directamente el script:
bash scripts/backup.sh
```

Para consultar la guía detallada de automatización con `cron`, sincronización con **Rclone** y el **Protocolo de Restauración ante fallos de hardware**, consulta el archivo [DEPLOYMENT_AND_BACKUP.md](file:///d:/CODIGOS/AppAna/DEPLOYMENT_AND_BACKUP.md).

---

## 🧪 Suite de Pruebas Automatizadas

Para ejecutar las pruebas unitarias e integradas de la aplicación:

```powershell
docker compose exec web python manage.py test
```

---

<div align="center">
  <sub>Desarrollado para la gestión y trazabilidad de laboratorios clínicos veterinarios.</sub>
</div>
