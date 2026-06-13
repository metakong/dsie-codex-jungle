import logging
from typing import Any

import httpx
from fastapi import HTTPException

from core.config import settings

logger = logging.getLogger("jungle.pocketbase")

_admin_token: str | None = None
_client: httpx.AsyncClient | None = None


def _get_client() -> httpx.AsyncClient:
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(timeout=10.0)
    return _client


async def _authenticate() -> str:
    """Authenticate as PocketBase admin and cache the token."""
    global _admin_token
    if not settings.pocketbase_admin_email or not settings.pocketbase_admin_password:
        logger.warning("PocketBase admin credentials not configured — skipping auth")
        return ""

    client = _get_client()
    try:
        # Try PocketBase v0.23+ superusers endpoint first
        resp = await client.post(
            f"{settings.pocketbase_url}/api/collections/_superusers/auth-with-password",
            json={
                "identity": settings.pocketbase_admin_email,
                "password": settings.pocketbase_admin_password,
            },
        )
        if resp.status_code == 404:
            # Fall back to pre-v0.23 admins endpoint
            resp = await client.post(
                f"{settings.pocketbase_url}/api/admins/auth-with-password",
                json={
                    "identity": settings.pocketbase_admin_email,
                    "password": settings.pocketbase_admin_password,
                },
            )
        resp.raise_for_status()
        data = resp.json()
        _admin_token = data.get("token", "")
        logger.info("PocketBase admin authenticated successfully")
        return _admin_token
    except httpx.RequestError as e:
        logger.error(f"PocketBase auth request failed: {e}")
        raise HTTPException(status_code=503, detail="PocketBase unavailable")
    except httpx.HTTPStatusError as e:
        logger.error(f"PocketBase auth returned {e.response.status_code}")
        raise HTTPException(status_code=503, detail="PocketBase auth failed")


def _auth_headers() -> dict[str, str]:
    """Return Authorization header if we have a token."""
    if _admin_token:
        return {"Authorization": f"Bearer {_admin_token}"}
    return {}


async def _request_with_retry(
    method: str,
    url: str,
    **kwargs: Any,
) -> httpx.Response:
    """Make an authenticated request, re-authenticating on 401."""
    global _admin_token
    client = _get_client()

    # Ensure we have a token on first call
    if _admin_token is None and settings.pocketbase_admin_email:
        await _authenticate()

    headers = {**kwargs.pop("headers", {}), **_auth_headers()}

    try:
        resp = await client.request(method, url, headers=headers, **kwargs)
    except httpx.RequestError as e:
        logger.error(f"PocketBase request failed: {e}")
        raise HTTPException(status_code=503, detail="PocketBase unavailable")

    # Re-authenticate on 401 and retry once
    if resp.status_code == 401 and settings.pocketbase_admin_email:
        _admin_token = None
        await _authenticate()
        headers = {**kwargs.pop("headers", {}), **_auth_headers()}
        try:
            resp = await client.request(method, url, headers=headers, **kwargs)
        except httpx.RequestError as e:
            logger.error(f"PocketBase retry request failed: {e}")
            raise HTTPException(status_code=503, detail="PocketBase unavailable")

    return resp


async def pb_create_record(collection: str, data: dict) -> dict:
    """Create a record in a PocketBase collection."""
    url = f"{settings.pocketbase_url}/api/collections/{collection}/records"
    resp = await _request_with_retry("POST", url, json=data)
    try:
        resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"PocketBase create failed ({collection}): {e.response.text}")
        raise HTTPException(status_code=503, detail="PocketBase write failed")
    return resp.json()


async def pb_get_records(collection: str, filter: str) -> list[dict]:
    """Query a PocketBase collection with a filter string."""
    url = f"{settings.pocketbase_url}/api/collections/{collection}/records"
    resp = await _request_with_retry("GET", url, params={"filter": filter})
    try:
        resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"PocketBase query failed ({collection}): {e.response.text}")
        raise HTTPException(status_code=503, detail="PocketBase query failed")
    data = resp.json()
    return data.get("items", [])


async def pb_update_record(collection: str, record_id: str, data: dict) -> dict:
    """Update a record by ID in a PocketBase collection."""
    url = f"{settings.pocketbase_url}/api/collections/{collection}/records/{record_id}"
    resp = await _request_with_retry("PATCH", url, json=data)
    try:
        resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"PocketBase update failed ({collection}/{record_id}): {e.response.text}")
        raise HTTPException(status_code=503, detail="PocketBase update failed")
    return resp.json()
