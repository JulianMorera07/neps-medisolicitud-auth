from passlib.context import CryptContext
from ..dtos.auth_dtos import RegisterRequestDTO, UserResponseDTO
from ...domain.entities.user import User
from ...domain.ports.user_repository import UserRepositoryPort

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class RegisterUserUseCase:
    def __init__(self, user_repository: UserRepositoryPort) -> None:
        self._repo = user_repository

    async def execute(self, dto: RegisterRequestDTO) -> UserResponseDTO:
        if await self._repo.exists_by_email(dto.email):
            raise ValueError("Ya existe un usuario registrado con este correo electrónico")

        user = User(
            email=dto.email,
            full_name=dto.full_name,
            hashed_password=_pwd_context.hash(dto.password),
        )
        saved = await self._repo.save(user)
        return UserResponseDTO(
            id=saved.id,
            email=saved.email,
            full_name=saved.full_name,
            is_active=saved.is_active,
        )
