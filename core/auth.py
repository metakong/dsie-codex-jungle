from fastapi import Header, HTTPException, status
from core.config import settings


async def verify_secret(x_jungle_secret: str = Header(default="")) -> None:
    if not settings.jungle_secret_key:
        # Dev mode: no secret configured, warn and pass through
        return
    if x_jungle_secret != settings.jungle_secret_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing x-jungle-secret header.",
        )
