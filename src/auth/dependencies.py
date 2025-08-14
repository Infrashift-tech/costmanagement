from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from src.auth.utils import decode_token
from src.db.main import sessionInstance
from src.auth.service import AuthService
from src.db.models import User
from starlette.status import HTTP_401_UNAUTHORIZED
from typing import Annotated

auth_service = AuthService()

class AccessTokenBearer(OAuth2PasswordBearer):
    def __init__(self, tokenUrl="/auth/login", auto_error=True):
        super().__init__(tokenUrl=tokenUrl, auto_error=auto_error)

    async def __call__(self, request):
        token = request.cookies.get("access_token")
        if not token:
            raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Token not provided")

        token_data = decode_token(token)
        if not token_data:
            raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid token")

        return token_data

async def get_current_user(
    session: sessionInstance,
    tokenData: dict = Depends(AccessTokenBearer())
):
    user_email = tokenData["user"]["email"]
    user_data = await auth_service.get_user_by_email(user_email, session)
    if not user_data:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="User not found")

    return user_data

current_user_data = Annotated[User, Depends(get_current_user)]