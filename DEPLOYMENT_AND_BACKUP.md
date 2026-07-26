# Guía Técnica: Despliegue Local Permanente, Respaldos y Recuperación ante Desastres

Este documento detalla la arquitectura de infraestructura local, automatización de respaldos de base de datos PostgreSQL, sincronización externa a la nube y protocolo de restauración para el **Sistema de Gestión de Laboratorio Clínico Veterinario (Vet-Lab)**.

---

## 1. Arquitectura de Despliegue y Exposición Segura

El sistema se ejecuta localmente mediante **Docker Compose** en un equipo servidor físico. Para exponer la aplicación a internet de forma segura sin requerir la apertura de puertos en el router local, se utiliza **Ngrok** como túnel HTTPS inverso.

### Servicios Activos (`docker-compose.yml`)
* **`db`**: Servidor de Base de Datos PostgreSQL 15 Alpine.
* **`web`**: Servidor de aplicaciones WSGI (Django / Gunicorn).
* **`nginx`**: Proxy inverso local que sirve archivos estáticos (`/static/`), multimedia (`/media/`) y enruta peticiones al contenedor `web`.
* **`ngrok`**: Túnel público HTTPS cifrado apuntando al contenedor `nginx:80`.

---

## 2. Estrategia de Respaldo Automatizado

Dado que el entorno es un servidor PC local, es imprescindible proteger la información clínica contra fallas de disco duro o desastres físicos.

El script en Bash [`scripts/backup.sh`](file:///d:/CODIGOS/AppAna/scripts/backup.sh) realiza automáticamente:
1. Volcado completo de la base de datos PostgreSQL (`pg_dump`) desde el contenedor Docker activo.
2. Compresión instantánea en formato `.sql.gz`.
3. Estampado de fecha y hora en el nombre del archivo (ejemplo: `backup_vetlab_20260726_020000.sql.gz`).
4. Rotación local automatizada: elimina copias locales con una antigüedad mayor a 7 días.
5. Sincronización a la nube utilizando **Rclone** (Google Drive, Amazon S3, Dropbox, etc.).

---

## 3. Guía Paso a Paso para la Configuración

### Paso 1: Otorgar permisos de ejecución al script
En la máquina host (Linux / WSL / macOS), otorga permisos al script de respaldo:

```bash
chmod +x scripts/backup.sh
```

---

### Paso 2: Configurar la Sincronización a la Nube (Rclone)

1. Instala Rclone en el host:
   ```bash
   curl https://rclone.org/install.sh | sudo bash
   ```
2. Configura un remoto (ejemplo: Google Drive):
   ```bash
   rclone config
   ```
   * Elige `n` para un nuevo remoto.
   * Asigna un nombre, por ejemplo: `gdrive`.
   * Selecciona el proveedor (`drive`) y sigue las instrucciones para vincular tu cuenta de almacenamiento.
3. Prueba la conexión creando una carpeta remota:
   ```bash
   rclone mkdir gdrive:VetLab_Backups
   ```
4. Define la variable en el entorno o exporta el remoto en tu shell antes de ejecutar el script:
   ```bash
   export RCLONE_REMOTE="gdrive:VetLab_Backups"
   ```

---

### Paso 3: Automatización Local mediante `cron`

Para programar la ejecución diaria del respaldo a las **2:00 AM**, agrega una entrada en el `crontab` del host:

1. Abre el editor de crontab:
   ```bash
   crontab -e
   ```
2. Añade la siguiente línea (ajustando la ruta absoluta hacia tu proyecto):
   ```cron
   0 2 * * * export RCLONE_REMOTE="gdrive:VetLab_Backups" && /bin/bash /ruta/absoluta/AppAna/scripts/backup.sh >> /ruta/absoluta/AppAna/backups/cron.log 2>&1
   ```

---

## 4. Protocolo de Restauración ante Fallo Total o Desastre

En caso de fallo crítico de hardware (daño de disco, robo o reemplazo del servidor):

### Paso 1: Preparar la nueva PC / Servidor
1. Instala Docker y Docker Compose.
2. Clona el repositorio del proyecto e ingresa al directorio raíz.
3. Asegúrate de tener configurado el archivo `.env` o `src/.env`.

### Paso 2: Descargar el Respaldo desde la Nube
Si usas Rclone:
```bash
rclone copy gdrive:VetLab_Backups/backup_vetlab_YYYYMMDD_HHMMSS.sql.gz ./backups/
```

### Paso 3: Iniciar la Base de Datos
Levanta únicamente el contenedor de PostgreSQL para preparar la restauración:
```bash
docker-compose up -d db
```
*(Espera unos 5-10 segundos a que PostgreSQL acepte conexiones).*

### Paso 4: Ejecutar la Restauración del Volcado
Descomprime y restaura la estructura y datos directamente en el contenedor de PostgreSQL:

```bash
gunzip -c ./backups/backup_vetlab_YYYYMMDD_HHMMSS.sql.gz | docker exec -i appana-db-1 psql -U lab_user -d lab_db
```

### Paso 5: Desplegar el resto de la Aplicación
Una vez restaurada la base de datos, levanta la suite completa de contenedores:
```bash
docker-compose up -d
```
Verifica que la aplicación web y el túnel Ngrok estén funcionando correctamente consultando los logs:
```bash
docker-compose logs -f web nginx ngrok
```

---

## 5. Pruebas y Validación de Respaldos

Puedes validar el funcionamiento completo de la estrategia ejecutando manualmente el script en cualquier momento:

```bash
RCLONE_REMOTE="gdrive:VetLab_Backups" ./scripts/backup.sh
```

Verifica la salida de comprobación:
1. **Archivo generado localmente**: Consulta el directorio `backups/`:
   ```bash
   ls -lh backups/
   ```
2. **Log de ejecución**: Revisa `backups/backup.log`.
3. **Verificación en Nube**: Confirma en la interfaz de Google Drive (o mediante `rclone ls gdrive:VetLab_Backups`) que el archivo `.sql.gz` se haya subido.
