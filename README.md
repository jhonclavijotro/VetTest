# VET-LAB Ana - Sistema de Gestión de Laboratorio Clínico Veterinario

VET-LAB Ana es una aplicación web empresarial en la nube diseñada para automatizar el flujo de trabajo de laboratorios clínicos veterinarios, gestionar pacientes (mascotas) y optimizar el seguimiento de muestras mediante trazabilidad con códigos QR y almacenamiento en la nube (Google Drive).

## 🚀 Características Core

*   **Autenticación y RBAC (Control de Acceso Basado en Roles):**
    *   `Administrador del Laboratorio:` Control total, gestión de muestras, carga de resultados y dashboards financieros interactivos.
    *   `Cliente del Laboratorio (Clínicas Veterinarias / Médicos):` Registro de pacientes, solicitudes de exámenes, y descarga de reportes PDF de resultados.
    *   `Responsable del Paciente (Propietarios):` Consulta rápida del estado de exámenes mediante código de orden, y descargas de resultados completados.
*   **Trazabilidad con Códigos QR:** Generación automática de etiquetas QR con metadatos del paciente para identificar muestras físicas.
*   **Lista de Trabajo Reactiva (HTMX):** Panel de control para el personal del laboratorio que permite actualizar fases de procesamiento y subir PDFs de resultados en tiempo real sin recargar la página.
*   **Dashboard Financiero y Operativo:** Métricas de agregación real (ORM) y gráficos interactivos con **Chart.js** de facturación semanal y pruebas más solicitadas.
*   **Almacenamiento en Google Drive:** Integración robusta para guardar reportes PDF de resultados en carpetas compartidas de Google Drive mediante cuentas de servicio seguras.

---

## 🛠️ Stack Tecnológico

*   **Backend:** Python 3.11 con Django 5.0 (ORM, Django Admin, System Messages).
*   **Frontend:** Django Templates + Tailwind CSS + HTMX (reactividad ligera) + Chart.js (gráficos interactivos).
*   **Base de Datos:** PostgreSQL 15.
*   **Almacenamiento:** Local (desarrollo) o Google Drive (producción) mediante `django-googledrive-storage`.
*   **Infraestructura:** Docker y Docker Compose (Nginx como balanceador y servidor de estáticos, Gunicorn como servidor de aplicación WSGI).
*   **Optimización:** Dockerfile Multi-stage Builds para imágenes de producción seguras y de bajo peso.

---

## 🔧 Configuración del Almacenamiento en Google Drive

Para habilitar la subida automática de PDFs de resultados a Google Drive de manera desasistida, sigue estos pasos:

1.  **Habilitar la API:** Ve a [Google Cloud Console](https://console.cloud.google.com/), crea un proyecto y habilita la **Google Drive API**.
2.  **Cuenta de Servicio:** Ve a *IAM y administración* > *Cuentas de servicio*, crea una cuenta de servicio (ej. `vet-lab-storage`) y copia el correo electrónico generado.
3.  **Descargar Credenciales:** Entra a la cuenta de servicio creada, ve a la pestaña *Claves*, haz clic en *Agregar clave* > *Crear clave nueva* (formato **JSON**) y descarga el archivo seguro. Copia todo el contenido de este archivo JSON.
4.  **Crear Carpeta:** En tu Google Drive personal o institucional, crea una carpeta llamada `VET-LAB-MEDIA`.
5.  **Compartir Carpeta:** Comparte la carpeta `VET-LAB-MEDIA` con el correo electrónico de la cuenta de servicio (del paso 2) otorgándole permisos de **Editor**.
6.  **Configurar Variables de Entorno:** Pega el contenido del JSON y la bandera correspondiente en el archivo `.env` (ver sección de variables abajo).

---

## 📦 Instrucciones de Despliegue con Docker

### Requisitos Previos
*   Docker instalado
*   Docker Compose instalado

### Pasos para el Despliegue

1.  **Clonar el repositorio:**
    ```bash
    git clone https://github.com/tu-usuario/AppAna.git
    cd AppAna
    ```

2.  **Configurar las Variables de Entorno:**
    Crea un archivo `.env` en la raíz del proyecto basándote en la siguiente plantilla:

    ```env
    # Configuración de Django
    SECRET_KEY=django-insecure-tu-clave-secreta-aqui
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

    # Configuración de Ngrok (Opcional, para exponer la app a Internet)
    NGROK_AUTHTOKEN=tu-token-de-ngrok-aqui
    NGROK_DOMAIN=tu-dominio-estatico.ngrok-free.dev
    ```

3.  **Compilar y levantar los contenedores con Docker Compose:**
    ```bash
    docker-compose up --build -d
    ```

4.  **Ejecutar las migraciones de Base de Datos:**
    ```bash
    docker-compose exec web python manage.py migrate
    ```

5.  **Crear la cuenta de Administrador (Superusuario):**
    ```bash
    docker-compose exec web python manage.py createsuperuser
    ```

6.  **Acceder a la aplicación:**
    *   Portal Web y Aplicación (Local): `http://localhost` (puerto 80 gestionado por Nginx).
    *   Área de Administración de Django (Local): `http://localhost/admin/`.
    *   Túnel Ngrok (Público): Si configuraste el token y el dominio de Ngrok, puedes acceder a la app desde Internet a través de tu URL pública (ej. `https://chiquita-unstructural-maura.ngrok-free.dev`).
    *   Panel de Control de Ngrok (Local): `http://localhost:4040` (para revisar logs de tráfico y estado del túnel).

---

## 🧪 Ejecutar la Suite de Pruebas

Para ejecutar las pruebas automatizadas de seguridad, flujos de laboratorio, integraciones HTMX y control de acceso:

```bash
docker-compose exec web python manage.py test
```
