from fastapi import APIRouter
from utils.emails_service import send_email
from src.schemas.invite_email import InviteEmailRequest

router = APIRouter(prefix="/org", tags=["Organization"])


@router.post("/invite")
async def invite_user(payload: InviteEmailRequest):
    email = payload.email

    if not email:
        return {"error": "Email is required"}

    invite_link = "http://localhost:3000/invite"

    send_email(
        to_email=payload.email,
        invite_link=invite_link
    )

    return {
        "message": "Invite email sent successfully",
        "email": payload.email
    }