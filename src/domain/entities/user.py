from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class User:
    email: str
    full_name: str
    hashed_password: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None

    def deactivate(self) -> None:
        self.is_active = False
        self.updated_at = datetime.utcnow()
