import asyncio
from dataclasses import dataclass

from fastapi import HTTPException, status
from firebase_admin import auth as firebase_auth


@dataclass
class AuthenticatedUser:
    user_id: str
    email: str


class AuthClient:
    async def validate_token(self, token: str) -> AuthenticatedUser:
        try:
            decoded = await asyncio.to_thread(firebase_auth.verify_id_token, token)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            ) from exc

        return AuthenticatedUser(
            user_id=decoded["uid"],
            email=decoded.get("email", ""),
        )
