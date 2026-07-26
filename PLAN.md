# Documento de Requisitos del Producto (PRD) e Inicialización del Proyecto (Actualizado)

**Rol y Objetivo**
Actúa como un Arquitecto de Software y Desarrollador Python/Django experto. Tu objetivo es diseñar la arquitectura y generar el código base para un Sistema de Gestión de Laboratorio Clínico Veterinario en la nube.

---

## 1. Descripción General del Sistema
La aplicación solucionará el desorden en el seguimiento de muestras y automatizará el flujo de trabajo del laboratorio. Permitirá organizar, rastrear y gestionar exámenes clínicos, generar códigos QR para la trazabilidad de muestras, administrar pacientes y visualizar las finanzas del negocio de forma interactiva y segura.

---

## 2. Stack Tecnológico Estricto

*   **Backend:** Python con Django 5.0. Utilizar Django ORM, Django Admin (personalizado) y Django Authentication.
*   **Seguridad y RBAC (Mejora Técnica 4):** Implementar middlewares y mixins de control de acceso personalizados (como `RoleRequiredMixin`) en las vistas para garantizar que solo los usuarios autorizados accedan a la información correspondiente de forma limpia y DRY.
*   **Frontend:** Django Templates integrando **HTMX** (para reactividad y actualizaciones de estado asíncronas en tiempo real sin recargar la página) y **Tailwind CSS** (para un diseño premium).
*   **Base de Datos:** PostgreSQL para producción y SQLite como alternativa configurable para desarrollo local rápido.
*   **Almacenamiento (Mejora Técnica 1):** Conexión nativa de Django vía `django-storages` hacia un servicio de almacenamiento compatible con S3 (AWS S3, MinIO o similar). Debe ser totalmente configurable mediante variables de entorno en `.env`, permitiendo alternar fácilmente a almacenamiento local durante el desarrollo.
*   **Infraestructura (Mejora Técnica 3):** Docker y Docker Compose para despliegue. El `Dockerfile` del backend debe usar **Multi-stage Builds** para separar las dependencias de compilación del entorno de ejecución final, logrando contenedores optimizados en peso y seguridad. Nginx se utilizará como proxy inverso y balanceador de carga para servir la app mediante Gunicorn y enrutar estáticos y medios.

---

## 3. Roles de Usuario (RBAC)
*   **Administrador del Laboratorio:** Control total, gestión de estados de muestras, catálogo de pruebas, cobros y dashboard financiero.
*   **Cliente del Laboratorio (Veterinarias/Médicos):** Pueden registrar pacientes, solicitar exámenes, monitorear el estado de sus muestras en tiempo real y descargar resultados firmados en PDF.
*   **Responsable del Paciente (Dueño del animal):** Acceso seguro y limitado para ver el historial clínico de su mascota y descargar resultados finales en PDF.

---

## 4. Módulos y Funcionalidades Core

### 📋 Módulo de Trazabilidad, Casos y Workflow
*   Creación de "Orden de Servicio" por cada caso.
*   Generación automática de un código QR con la metadata del paciente para etiquetar muestras físicas.
*   **Trazabilidad Reactiva (Mejora UI/UX 3):** Listados del personal de laboratorio donde el cambio de estado de la muestra (Ingresada -> En Proceso -> Completada) se realiza asíncronamente con un clic usando HTMX, con transiciones visuales y notificaciones toast de éxito instantáneas.
*   Propiedades del caso: Valor de cobro, vigencia de la orden y asignación del paciente.

### 🐾 Módulo de Pacientes
*   Perfiles de pacientes con ficha de características, historial detallado de exámenes y números de contacto (dueño y veterinaria referidora).
*   Buscador rápido e interactivo de pacientes.

### 📊 Módulo Financiero y Dashboard Administrativo
*   Catálogo de pruebas con precios y tiempos estimados.
*   **Dashboard Visual Administrativo (Mejora UI/UX 2):** Un panel interactivo con gráficos visuales y limpios (usando `Chart.js` o `ApexCharts` renderizados dinámicamente) que presente de manera ejecutiva:
    *   Ingresos mensuales y acumulados.
    *   Exámenes más solicitados.
    *   Balance general del negocio y carga de trabajo en proceso.

### 🎨 Portal Web y UI (Mejora UI/UX 1)
*   **Diseño Premium:** Estética moderna, limpia y confiable. Paleta de colores basada en verdes clínicos, blancos y grises de alto contraste.
*   **Experiencia de Usuario:** Micro-animaciones en botones, estados de hover elegantes, transiciones fluidas de HTMX y alertas flotantes para interacción interactiva.
*   **Espacios públicos:** Sección informativa y de publicaciones (promociones, noticias del laboratorio).
*   **Zonas transaccionales:** Formularios reactivos para la solicitud rápida de exámenes y un portal de descarga seguro para resultados en PDF.

---

## 5. Comandos de Inicialización y Despliegue
1. Levantar el entorno local con Docker Compose:
   ```bash
   docker-compose up --build -d
   ```
2. Ejecutar migraciones en el contenedor:
   ```bash
   docker-compose exec web python manage.py migrate
   ```
3. Crear superusuario inicial:
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```
4. Correr la suite de pruebas unitarias:
   ```bash
   docker-compose exec web python manage.py test
   ```
