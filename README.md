# 🔐 Auth Service

Microservicio de autenticación construido con **FastAPI** y **arquitectura hexagonal (Ports & Adapters)**.

## Stack

| Capa | Tecnología |
|------|-----------|
| Framework | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 async |
| Base de datos | PostgreSQL 16 |
| Autenticación | JWT (PyJWT) |
| Hash de contraseñas | bcrypt (passlib) |
| Validación | Pydantic v2 |
| Servidor | Uvicorn |

---

## Arquitectura Hexagonal

```
auth-service/
├── main.py                              # Punto de entrada FastAPI
└── src/
    ├── domain/                          # ★ Núcleo — cero dependencias externas
    │   ├── entities/
    │   │   └── user.py                  # Entidad User (dataclass pura)
    │   └── ports/
    │       ├── user_repository.py       # Puerto: contrato del repositorio (ABC)
    │       └── token_service.py         # Puerto: contrato del servicio JWT (ABC)
    │
    ├── application/                     # Casos de uso — orquesta el dominio
    │   ├── use_cases/
    │   │   ├── register_user.py
    │   │   └── login_user.py
    │   └── dtos/
    │       └── auth_dtos.py             # DTOs de entrada/salida (Pydantic)
    │
    └── infrastructure/                  # Adaptadores — implementaciones concretas
        ├── adapters/
        │   ├── http/
        │   │   └── router.py            # Adaptador primario (FastAPI router)
        │   └── persistence/
        │       ├── orm_models.py        # Modelos SQLAlchemy
        │       ├── user_repository.py   # Adaptador secundario (PostgreSQL)
        │       └── jwt_service.py       # Adaptador secundario (JWT)
        └── config/
            ├── settings.py              # Variables de entorno (pydantic-settings)
            └── database.py              # Engine y sesión async
```

---

## Levantar con Docker Compose

```bash
# Copiar variables de entorno
cp .env.example .env

# Levantar servicio + base de datos
docker compose up -d --build

# Ver logs
docker compose logs -f auth-service
```

El servicio queda disponible en `http://localhost:8000`

---

## Levantar en local (sin Docker)

```bash
# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
.venv\Scripts\activate         # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar entorno
cp .env.example .env
# Editar .env con tu DATABASE_URL local

# Ejecutar
uvicorn main:app --reload --port 8000
```

---

## Endpoints

| Método | Ruta | Descripción | Auth |
|--------|------|-------------|------|
| `POST` | `/auth/register` | Registrar usuario | ❌ |
| `POST` | `/auth/login` | Login → JWT | ❌ |
| `GET` | `/health` | Estado del servicio | ❌ |
| `GET` | `/docs` | Swagger UI interactivo | ❌ |

### POST `/auth/register`

```json
// Request
{
  "email": "usuario@ejemplo.com",
  "full_name": "Juan Pérez",
  "password": "Segura123"
}

// Response 201
{
  "id": "uuid",
  "email": "usuario@ejemplo.com",
  "full_name": "Juan Pérez",
  "is_active": true
}
```

**Reglas de contraseña:** mínimo 8 caracteres, al menos una mayúscula y un número.

### POST `/auth/login`

```json
// Request
{
  "email": "usuario@ejemplo.com",
  "password": "Segura123"
}

// Response 200
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user_id": "uuid",
  "email": "usuario@ejemplo.com",
  "full_name": "Juan Pérez"
}
```

---

## Variables de entorno

| Variable | Default | Descripción |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://...` | Conexión a PostgreSQL |
| `SECRET_KEY` | — | Clave para firmar JWT (**cambiar en prod**) |
| `ALGORITHM` | `HS256` | Algoritmo JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Duración del token |
| `DEBUG` | `false` | Activa SQL echo |
| `CORS_ORIGINS` | `["http://localhost:5173"]` | Orígenes permitidos |

> ⚠️ `SECRET_KEY` debe ser **idéntica** en el `medication-service` para que los tokens sean válidos entre servicios.

---

## Consideraciones de seguridad

- Contraseñas almacenadas con **bcrypt** (factor de costo 12)
- Tokens JWT firmados con HS256, expiración configurable
- Validación de esquema con Pydantic v2 en cada request
- Pool de conexiones con `pool_pre_ping=True` para resiliencia
