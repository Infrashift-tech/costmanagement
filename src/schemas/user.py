from pydantic import BaseModel, EmailStr
from typing import Optional

class InviteUserRequest(BaseModel):
    email: EmailStr
    firstname: Optional[str] = ""
    lastname: Optional[str] = ""