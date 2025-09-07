from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from starlette.status import HTTP_401_UNAUTHORIZED
from typing import Annotated
from src.auth.utils import decode_token
from src.db.main import sessionInstance
from src.auth.service import AuthService
from src.db.user import User

auth_service = AuthService()

class AccessTokenBearer(OAuth2PasswordBearer):
    def __init__(self, tokenUrl="/auth/login", auto_error=True):
        super().__init__(tokenUrl=tokenUrl, auto_error=auto_error)

    async def __call__(self, request: Request):   # FIXED typing
        # Prefer Authorization header, fallback to cookie
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1]
        else:
            token = request.cookies.get("access_token")

        if not token:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED, detail="Token not provided"
            )

        token_data = decode_token(token)
        if not token_data:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )

        return token_data


async def get_current_user(
    session: sessionInstance,
    tokenData: dict = Depends(AccessTokenBearer())
):
    user_email = tokenData.get("sub", {})  # safer dict access
    if not user_email:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid token data")

    user_data = await auth_service.get_user_by_email(user_email, session)
    if not user_data:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="User not found")

    return user_data


# Use this in routes
current_user_data = Annotated[User, Depends(get_current_user)]
