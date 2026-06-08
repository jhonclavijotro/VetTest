# VetTest Constitution

## Core Principles

### I. Arquitectura Modular
El backend se organiza en módulos con responsabilidad única (Django apps / FastAPI routers). Cada módulo debe ser autocontenido, intercambiable y testeable de forma independiente. Separación clara entre capas:
- **API layer:** Routers/Views — validación de entrada/salida
- **Business logic layer:** Services — reglas de negocio
- **Data layer:** Models/Repositorios — persistencia

Las dependencias entre módulos deben ser explícitas y mínimas. Prohibido el acoplamiento circular.

### II. APIs Consistentes y Documentadas
Toda API debe seguir principios RESTful con nomenclatura coherente:
- Uso obligatorio de **Pydantic** para schemas de request/response
- **OpenAPI/Swagger** generado automáticamente como documentación viva
- Versionado de APIs (`/api/v1/...`, `/api/v2/...`)
- Códigos HTTP semánticos (200, 201, 204, 400, 401, 403, 404, 422, 500)
- Mensajes de error consistentes y descriptivos

### III. Clean Code & Estándares (NO NEGOCIABLE)
- **PEP 8** como guía de estilo base
- **Type hints** obligatorios en todas las funciones públicas
- **Ruff** como linter + formatter (configuración compartida en `pyproject.toml`)
- **mypy** en modo estricto para type checking
- Nombres descriptivos en inglés para variables, funciones, clases y módulos
- Sin código muerto, sin imports no utilizados, sin `print()` en producción
- Funciones pequeñas con una sola responsabilidad (SRP)

### IV. Testing como Quality Gate
Todo el código nuevo debe tener tests antes de ser fusionado a `main` o `develop`. Los tests se escriben después de la implementación pero son requisito OBLIGATORIO para aprobar un PR.

**Cobertura mínima: 80%** (medida por rama completa, no solo líneas nuevas).

**Jerarquía de pruebas:**
| Tipo | Herramienta | Qué cubrir |
|------|-------------|------------|
| Unitarias | pytest | Lógica de negocio, helpers, utils, validaciones |
| Integración | pytest-django / pytest-asyncio | API endpoints, DB queries, integración entre módulos |
| E2E | Playwright | Flujos críticos de usuario (registro, login, CRUD principal) |

Prohibido mergear si algún test falla o la cobertura está por debajo del mínimo.

### V. Seguridad por Defecto (OWASP Top 10)
- **Validación estricta de inputs:** Pydantic (FastAPI) / Django Forms (Django)
- **Protección XSS:** Template escaping (Django) + sanitización de salida
- **CSRF:** Django CSRF middleware activo en todas las rutas mutables
- **SQL Injection:** ORM de Django / SQLAlchemy (prohibido SQL crudo no revisado)
- **Autenticación y autorización:** Verificar en cada endpoint protegido. Usar JWT (FastAPI) / Session auth (Django)
- **No exponer secrets:** Variables de entorno, `.env` en `.gitignore`, secretos rotados periódicamente
- **Rate limiting:** En endpoints públicos y de autenticación
- **Headers de seguridad:** CORS, CSP, HSTS, X-Content-Type-Options, X-Frame-Options

## Stack Tecnológico

| Capa | Tecnología |
|------|-----------|
| Lenguaje | Python 3.12+ |
| Backend principal | Django (admin, ORM, templates, formularios) |
| APIs de alto rendimiento | FastAPI |
| Base de datos | PostgreSQL |
| Testing | pytest, pytest-django, pytest-asyncio, Playwright, coverage.py |
| Linter / Formatter | ruff |
| Type checker | mypy (strict mode) |
| Documentación API | OpenAPI / Swagger (auto-generado) |
| Control de versiones | Git + GitHub |
| CI/CD | GitHub Actions |

## Desarrollo y Flujo de Trabajo

### Estrategia de Ramas
```
main        ── producción (protegida, sin commits directos)
  └── develop   ── integración (protegida, sin commits directos)
       ├── feature/<nombre>  ── nueva funcionalidad
       └── fix/<nombre>      ── corrección de bugs
```

### Commits
Formato **Conventional Commits**:
```
tipo(alcance): mensaje en presente imperativo

tipos: feat, fix, refactor, test, docs, chore, style, perf, security
ejemplo: feat(auth): add JWT refresh token rotation
```

### Quality Gates (Pre-merge Checklist)
1. Ruff pasa sin errores (`ruff check . && ruff format --check .`)
2. mypy pasa sin errores (`mypy .`)
3. Todos los tests pasan (`pytest --cov --cov-fail-under=80`)
4. Cobertura ≥ 80%
5. Code Review aprobado por al menos 1 persona
6. Sin secrets/hardcoded credentials
7. Sin dependencias vulnerables (Dependabot / pip-audit)

### Code Review
El revisor debe verificar:
- Los tests cubren adecuadamente el nuevo código
- Validación de inputs y seguridad en endpoints
- Type hints correctos y completos
- Ausencia de código duplicado
- La documentación se actualizó si aplica
- No hay regresiones de rendimiento evidentes

## Documentación

- **README.md** por cada módulo/app Django explicando propósito, setup y endpoints clave
- **Docstrings** en todas las funciones/métodos públicos (formato Google o NumPy)
- **OpenAPI/Swagger** generado automáticamente desde los Pydantic schemas
- **CHANGELOG.md** con cambios agrupados por versión (formato Keep a Changelog)

## Gobernanza

- Esta constitución **prevalece** sobre prácticas ad-hoc o preferencias personales
- **Enmiendas** requieren: documento de propuesta → discusión en equipo → aprobación por mayoría → plan de migración
- **Violaciones** detectadas en Code Review deben corregirse antes del merge
- La constitución se **revisa y actualiza** cada 6 meses o cuando un cambio sustancial lo requiera
- **Versionado semántico** (MAJOR.MINOR.PATCH): MAJOR si se elimina un principio, MINOR si se agrega, PATCH si se corrige redacción

**Version**: 1.0.0 | **Ratified**: 2026-06-07 | **Last Amended**: 2026-06-07
