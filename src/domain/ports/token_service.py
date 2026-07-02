from abc import ABC, abstractmethod
from typing import Optional


class TokenServicePort(ABC):
    @abstractmethod
    def create_access_token(self, user_id: str, email: str) -> str:
        raise NotImplementedError

    @abstractmethod
    def verify_token(self, token: str) -> Optional[dict]:
        raise NotImplementedError
