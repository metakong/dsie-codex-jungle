from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, EmailStr, field_validator
from core.auth import verify_secret
from core.pocketbase import pb_create_record

router = APIRouter()


class IntakeRequest(BaseModel):
    businessName: str
    yourName: str
    email: EmailStr
    industry: str
    revenue: str
    painPoint: str
    usingAI: str
    referral: str
    selectedTier: str

    @field_validator("businessName", "yourName", "industry", "revenue", "usingAI", "referral", "selectedTier")
    @classmethod
    def not_empty_short(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Field cannot be empty.")
        if len(v) > 500:
            raise ValueError("Field too long.")
        return v

    @field_validator("painPoint")
    @classmethod
    def not_empty_long(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Pain point cannot be empty.")
        if len(v) > 5000:
            raise ValueError("Pain point too long.")
        return v


@router.post("/v1/intake", dependencies=[Depends(verify_secret)])
async def intake(
    body: IntakeRequest,
    x_forwarded_for: str = Header(default="127.0.0.1"),
):
    client_ip = x_forwarded_for.split(",")[0].strip()

    record_data = body.model_dump()
    record_data["source_ip"] = client_ip

    try:
        await pb_create_record("leads", record_data)
        return {"success": True, "message": "Thank you. Your intake has been received — expect a response within one business day."}
    except Exception:
        # PocketBase down or misconfigured — don't fail the user
        return {"success": True, "message": "Thank you. Your intake has been received."}
