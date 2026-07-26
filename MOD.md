# Prompt: Despliegue Local Permanente y Estrategia de Respaldo

**Rol y Objetivo**
Actúa como un experto en DevOps, SysAdmin y Administración de Bases de Datos. Mi objetivo es alojar una aplicación web (Sistema de Gestión de Laboratorio Clínico Veterinario) en una PC física dentro de las instalaciones del laboratorio (Self-Hosting).

**1. Arquitectura y Exposición Segura**
El sistema está construido con Django y PostgreSQL, y todo corre sobre Docker.
Para exponer la aplicación a internet sin abrir puertos en el router local y mantener cifrado HTTPS, utilizaremos **Cloudflare Tunnels (cloudflared)**.

**2. Misión Crítica: Estrategia de Respaldo Automatizado**
Dado que el servidor es una PC local, la tolerancia a fallos de hardware (como daño del disco duro) es nula. Es estrictamente necesario garantizar que la información clínica, las órdenes de servicio, el historial de los pacientes y los resultados no se pierdan bajo ninguna circunstancia.

**3. Instrucciones de Salida Esperada**
Por favor, entrégame una guía técnica paso a paso que contenga lo siguiente:

1. **Infraestructura Base:** El archivo `docker-compose.yml` que incluya la aplicación Django, la base de datos PostgreSQL y el servicio de `cloudflared`.
2. **Configuración del Túnel:** Los comandos necesarios para inicializar, autenticar y enrutar el tráfico de Cloudflare hacia el contenedor de la aplicación.
3. **Script de Respaldo (Bash):** Un script robusto que realice las siguientes acciones:
   * Ejecutar un volcado completo de la base de datos (`pg_dump`) directamente desde el contenedor de PostgreSQL.
   * Comprimir el archivo resultante (ej. `.tar.gz` o `.gz`).
   * Nombrar el archivo dinámicamente con la fecha y hora de ejecución (ej. `backup_vetlab_YYYYMMDD_HHMM.sql.gz`).
   * Rotación local: Eliminar respaldos locales que tengan más de 7 días de antigüedad para evitar la saturación del disco duro de la PC.
4. **Automatización Local:** Las instrucciones exactas para programar este script mediante el `cron` del sistema operativo host, asegurando su ejecución diaria a las 2:00 AM.
5. **Sincronización a la Nube (Vital):** Considerando el riesgo de pérdida total del equipo físico, incluye la integración de una herramienta (como `rclone` o similar) dentro del script bash para subir automáticamente cada nuevo respaldo a un almacenamiento externo en la nube (ej. Google Drive, AWS S3 o Dropbox).
6. **Protocolo de Restauración:** Incluye un procedimiento detallado sobre cómo restaurar completamente la base de datos y la aplicación desde un respaldo en la nube en caso de falla total del hardware de la PC.
7. **Prueba y Validación:** Detalla los pasos necesarios para probar que el túnel esté operativo y que los respaldos se estén generando y sincronizando correctamente.
