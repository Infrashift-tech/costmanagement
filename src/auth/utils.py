from fastapi import HTTPException
from fastapi.security import OAuth2PasswordBearer
import jwt
import requests
from src.config import Config
from src.db.user import User
from sqlalchemy.ext.asyncio import AsyncSession

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_google_user_info(token: str):
    user_info_url = "https://www.googleapis.com/oauth2/v3/userinfo"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(user_info_url, headers=headers)

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail="Failed to fetch user info from Google")

    return response.json()

async def create_or_update_user(user_info: dict, session: AsyncSession):
    user_email = user_info.get("email")
    user_name = user_info.get("name")
    
    # Check if user already exists
    existing_user = await session.execute(select(User).where(User.email == user_email))
    user = existing_user.scalars().first()

    if not user:
        # Create a new user if not exists
        user = User(email=user_email, name=user_name)
        session.add(user)
        await session.commit()
    
    return user

def decode_token(token: str):
    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid token")