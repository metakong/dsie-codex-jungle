from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, field_validator
from core.auth import verify_secret
from core.rate_limiter import check_demo_rate_limit
from agents.chain import run_demo_chain

router = APIRouter()


class DemoRequest(BaseModel):
    businessType: str
    painPoint: str

    @field_validator("businessType", "painPoint")
    @classmethod
    def not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Field cannot be empty.")
        if len(v) > 500:
            raise ValueError("Field exceeds maximum length of 500 characters.")
        return v


@router.post("/v1/demo", dependencies=[Depends(verify_secret)])
async def demo(
    request: Request,
    body: DemoRequest,
    x_forwarded_for: str = Header(default="127.0.0.1"),
):
    client_ip = x_forwarded_for.split(",")[0].strip()

    allowed = await check_demo_rate_limit(client_ip)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Maximum 3 analyses per 24 hours.",
        )

    async def stream():
        async for chunk in run_demo_chain(body.businessType, body.painPoint):
            yield chunk

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
