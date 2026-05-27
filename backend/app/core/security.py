from dataclasses import dataclass
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status

from app.core.config import Settings, get_settings
@dataclass(frozen=True)
class CurrentUser:
    id: UUID
    access_token: str | None = None


async def get_current_user(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> CurrentUser:
    # Offline mode intentionally avoids cloud auth. A stable local user keeps the
    # repository boundary compatible with multi-user storage later.
    authorization = request.headers.get("authorization", "")
    token = authorization.removeprefix("Bearer ").strip() if authorization.startswith("Bearer ") else None

    if token and token.startswith("local-user:"):
        try:
            return CurrentUser(id=UUID(token.removeprefix("local-user:")), access_token=token)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid local user token") from exc

    return CurrentUser(id=UUID("00000000-0000-4000-8000-000000000001"), access_token=token)
