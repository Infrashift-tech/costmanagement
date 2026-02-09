from fastapi import APIRouter
from src.schemas.invite_email import InviteEmailRequest
from utils.emails_service import send_email
from src.db.main import sessionInstance

router = APIRouter(
    prefix="/org",
    tags=["Organization"]
)

@router.post("/invite")
async def invite_user(
    payload: InviteEmailRequest,
    session: sessionInstance
):
    invite_link = f"http://localhost:3000/set-password?email={payload.email}"

    # organization_id abhi optional rakho
    await send_email(
        session=session,
        to_email=payload.email,
        invite_link=invite_link,
        organization_id=None
    )

    return {"message": "Invite email sent successfully"}