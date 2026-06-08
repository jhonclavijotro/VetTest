import json
from pathlib import Path

from decouple import config
from django.conf import settings
from django.core.management.base import BaseCommand
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/drive.file"]
TOKEN_KEY = "GOOGLE_DRIVE_TOKEN"
CLIENT_ID_KEY = "GOOGLE_DRIVE_CLIENT_ID"
CLIENT_SECRET_KEY = "GOOGLE_DRIVE_CLIENT_SECRET"
FOLDER_ID_KEY = "GOOGLE_DRIVE_FOLDER_ID"

ENV_FILE = Path(settings.BASE_DIR) / ".env"


class Command(BaseCommand):
    help = "Configura la autenticación OAuth2 con Google Drive"

    def handle(self, *args, **options):
        client_id = config(CLIENT_ID_KEY, default="")
        client_secret = config(CLIENT_SECRET_KEY, default="")

        if not client_id or not client_secret:
            self.print_instructions()
            return

        client_config = {
            "installed": {
                "client_id": client_id,
                "client_secret": client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": ["urn:ietf:wg:oauth:2.0:oob", "http://localhost"],
            }
        }

        creds = None
        token_json = config(TOKEN_KEY, default="")
        if token_json:
            try:
                creds = Credentials.from_authorized_user_info(json.loads(token_json), SCOPES)
            except Exception:
                pass

        if creds and creds.valid:
            self.stdout.write(self.style.SUCCESS("✓ Google Drive ya está autenticado."))
            return

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            self._save_token(creds)
            self.stdout.write(self.style.SUCCESS("✓ Token actualizado exitosamente."))
            return

        flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
        creds = flow.run_local_server(port=8080, open_browser=True)
        self._save_token(creds)
        self.stdout.write(self.style.SUCCESS("\n✓ Autenticación completada exitosamente."))
        self.stdout.write(
            self.style.SUCCESS('  Los archivos se almacenarán en la carpeta "VetTest" de tu Google Drive.')
        )

    def _save_token(self, creds):
        token_json = creds.to_json()
        lines = []
        found = False
        if ENV_FILE.exists():
            with open(ENV_FILE) as f:
                for line in f:
                    if line.startswith(f"{TOKEN_KEY}="):
                        lines.append(f"{TOKEN_KEY}={token_json}\n")
                        found = True
                    else:
                        lines.append(line)
        if not found:
            lines.append(f"{TOKEN_KEY}={token_json}\n")
        with open(ENV_FILE, "w") as f:
            f.writelines(lines)

    def print_instructions(self):
        self.stdout.write(self.style.WARNING("Google Drive no está configurado."))
        self.stdout.write()
        self.stdout.write("Sigue estos pasos para configurarlo:")
        self.stdout.write()
        self.stdout.write("1. Ve a https://console.cloud.google.com/")
        self.stdout.write("2. Crea un proyecto nuevo o selecciona uno existente")
        self.stdout.write('3. Ve a "APIs y Servicios" → "Biblioteca"')
        self.stdout.write('4. Busca "Google Drive API" y actívala')
        self.stdout.write('5. Ve a "APIs y Servicios" → "Credenciales"')
        self.stdout.write('6. Haz clic en "Crear credenciales" → "ID de cliente de OAuth"')
        self.stdout.write('7. Si ves "Pantalla de consentimiento", configúrala:')
        self.stdout.write('   - User Type: "Externo"')
        self.stdout.write("   - Añade tu email como usuario de prueba")
        self.stdout.write('8. Tipo de aplicación: "Aplicación de escritorio"')
        self.stdout.write('9. Copia el "Client ID" y "Client Secret"')
        self.stdout.write()
        self.stdout.write("10. Agrega estas variables a tu archivo .env:")
        self.stdout.write(f"    {CLIENT_ID_KEY}=<tu-client-id>")
        self.stdout.write(f"    {CLIENT_SECRET_KEY}=<tu-client-secret>")
        self.stdout.write()
        self.stdout.write("11. Vuelve a ejecutar este comando:")
        self.stdout.write("    python manage.py setup_google_drive")
        self.stdout.write()
        self.stdout.write(self.style.WARNING("Nota: Si la pantalla de consentimiento muestra advertencia"))
        self.stdout.write('"App no verificada", haz clic en "Continuar" y luego')
        self.stdout.write('"Mostrar avanzado" → "Ir a ... (no seguro)"')
