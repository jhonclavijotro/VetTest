import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vet_test.settings")

django_asgi_app = get_asgi_application()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from vet_test.api import router

fastapi_app = FastAPI(title="VetTest API", docs_url="/docs")
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
fastapi_app.include_router(router, prefix="/api/v1")


async def application(scope, receive, send):
    if scope["type"] == "http" and scope["path"].startswith("/api/"):
        await fastapi_app(scope, receive, send)
    else:
        await django_asgi_app(scope, receive, send)
