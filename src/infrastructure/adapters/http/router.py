from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ....application.dtos.auth_dtos import (
    LoginRequestDTO,
    RegisterRequestDTO,
    TokenResponseDTO,
    UserResponseDTO,
)
from ....application.use_cases.login_user import LoginUserUseCase
from ....application.use_cases.register_user import RegisterUserUseCase
from ....infrastructure.adapters.persistence.jwt_service import JWTTokenService
from ....infrastructure.adapters.persistence.user_repository import PostgresUserRepository
from ....infrastructure.config.database import get_db
from ....infrastructure.config.settings import settings

router = APIRouter(prefix="/auth", tags=["Autenticación"])


def _token_service() -> JWTTokenService:
    return JWTTokenService(
        secret_key=settings.secret_key,
        algorithm=settings.algorithm,
        expire_minutes=settings.access_token_expire_minutes,
    )


@router.post(
    "/register",
    response_model=UserResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo usuario",
)
async def register(body: RegisterRequestDTO, db: AsyncSession = Depends(get_db)) -> UserResponseDTO:
    try:
        return await RegisterUserUseCase(PostgresUserRepository(db)).execute(body)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.post(
    "/login",
    response_model=TokenResponseDTO,
    summary="Iniciar sesión",
)
async def login(
    body: LoginRequestDTO,
    db: AsyncSession = Depends(get_db),
    token_svc: JWTTokenService = Depends(_token_service),
) -> TokenResponseDTO:
    try:
        return await LoginUserUseCase(PostgresUserRepository(db), token_svc).execute(body)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
