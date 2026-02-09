from pydantic import BaseModel, EmailStr

class InviteEmailRequest(BaseModel):
    email: EmailStr