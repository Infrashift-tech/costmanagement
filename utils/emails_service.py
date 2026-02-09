import smtplib
from email.message import EmailMessage
from sqlalchemy import select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.smtp_settings import SmtpSettings


async def send_email(
    session: AsyncSession,
    to_email: str,
    invite_link: str,
    organization_id: str | None = None
):
    """
    Fetch SMTP config from DB and send email
    """

    # 1️⃣ Fetch active SMTP config
    query = select(SmtpSettings).where(SmtpSettings.is_active == True)

    if organization_id:
        query = query.where(SmtpSettings.organizationId == organization_id)

    result = await session.execute(query)
    smtp_config = result.scalars().first()

    if not smtp_config:
        raise RuntimeError("No active SMTP configuration found in database")

    # 2️⃣ Build email
    msg = EmailMessage()
    msg["Subject"] = "You are invited"
    msg["From"] = smtp_config.smtp_username
    msg["To"] = to_email

    msg.set_content(
        f"""
Hi,

You have been invited.

Click the link below to join:
{invite_link}

Thanks
"""
    )

    # 3️⃣ Send email using DB SMTP config
    with smtplib.SMTP(smtp_config.smtp_server, smtp_config.smtp_port) as server:
        server.starttls()
        server.login(
            smtp_config.smtp_username,
            smtp_config.smtp_password
        )
        server.send_message(msg)