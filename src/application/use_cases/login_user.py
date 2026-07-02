from passlib.context import CryptContext
from ..dtos.auth_dtos import LoginRequestDTO, TokenResponseDTO
from ...domain.ports.user_repository import UserRepositoryPort
from ...domain.ports.token_service import TokenServicePort

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class LoginUserUseCase:
    def __init__(self, user_repository: UserRepositoryPort, token_service: TokenServicePort) -> None:
        self._repo = user_repository
        self._token_svc = token_service

    async def execute(self, dto: LoginRequestDTO) -> TokenResponseDTO:
        user = await self._repo.find_by_email(dto.email)

        if not user or not _pwd_context.verify(dto.password, user.hashed_password):
            raise ValueError("Credenciales inválidas")

        if not user.is_active:
            raise ValueError("La cuenta se encuentra inactiva")

        token = self._token_svc.create_access_token(user.id, user.email)
        return TokenResponseDTO(
            access_token=token,
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
        )
