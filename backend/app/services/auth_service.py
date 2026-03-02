import logging
from datetime import datetime, timezone, timedelta

import bcrypt
import jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = UserRepository(session)
        self._settings = get_settings()

    async def authenticate(self, username: str, password: str) -> str | None:
        user = await self._repo.get_by_username(username)
        if user is None:
            return None

        if not self._verify_password(password, user.password_hash):
            return None

        token = self._create_token(user.username)
        logger.info("User '%s' authenticated", username)
        return token

    def decode_token(self, token: str) -> str | None:
        try:
            payload = jwt.decode(
                token, self._settings.secret_key, algorithms=["HS256"]
            )
            return payload.get("sub")
        except jwt.InvalidTokenError:
            return None

    def _verify_password(self, password: str, password_hash: str) -> bool:
        return bcrypt.checkpw(password.encode(), password_hash.encode())

    def _create_token(self, username: str) -> str:
        expire = datetime.now(timezone.utc) + timedelta(
            hours=self._settings.jwt_expire_hours
        )
        payload = {"sub": username, "exp": expire}
        return jwt.encode(
            payload, self._settings.secret_key, algorithm="HS256",
        )
