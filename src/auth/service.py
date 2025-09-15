
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, and_
from src.db.user import User
from src.db.userorganization import UserOrganization
import httpx
from fastapi import HTTPException
from starlette.status import HTTP_400_BAD_REQUEST
from src.config import Config
from utils.globals import UserRole
from src.helper.hash import PasswordHasher
import jwt
import uuid

class AuthService:

    async def get_user_by_email(self, email: str, session: AsyncSession):
        # statement = select(User).where(User.email == email)
        # result = await session.execute(statement)
        # return result.scalars().first()
        statement = (select(User.id, User.email, UserOrganization.organization_id.label("organization_id"))
        .join(UserOrganization, User.id == UserOrganization.user_id, isouter=True)
        .where(User.email == email))
        result = await session.execute(statement)
        return result.first()

    async def validate_credentials(self, user: User, session: AsyncSession):
        password_hash = PasswordHasher()
        pwd_hash = password_hash.hash_password(user.password)
        statement = select(User).where(User.email == user.email)
        # statement = select(User).where(and_(User.email == user.email)), User.password == pwd_hash))
        result = await session.execute(statement)
        return result.scalars().first()

    async def is_user_exist(self, email: str, session: AsyncSession):
        user = await self.get_user_by_email(email, session)
        return user is not None

    async def create_user(self, user: User, session: AsyncSession):
        try:
            if user:
                password_hash = PasswordHasher()
                pwd_hash = password_hash.hash_password(user.password)
                user = User(
                    id=uuid.uuid4(),
                    email=user.email,
                    passsword=pwd_hash,
                    firstname=user.firstname,
                    lastname=user.lastname,
                    organization=0,
                    image="",
                    provider='CREDENTIALS',
                    role=UserRole.ADMIN.value
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
            return user
        except Exception as e:
            raise


    async def update_user(self, user: User, data: dict, session: AsyncSession):
        for key, value in data.items():
            setattr(user, key, value)
        await session.commit()
        return user

    async def create_google_user(self, user_email: str, user_name: str, picture: str, session: AsyncSession):
        parts = user_name.split()
        first_name = parts[0]
        last_name = parts[-1] if len(parts) > 1 else ""
        user = User(
            id=uuid.uuid4(),
            email=user_email,
            firstname=first_name,
            lastname=last_name,
            image=picture,
            provider='GOOGLE',
            role=UserRole.ADMIN.value
        )
        session.add(user)
        await session.commit()
        return user

    async def google_callback_handler(self, code: str, session: AsyncSession):
        token_data = await self.exchange_code_for_token(code)
        user_info = await self.get_user_info(token_data['access_token'])
        
        user_id = None
        user_email = user_info['email']
        user = await self.get_user_by_email(user_email, session)

        if not user:
            user = User(
                id=uuid.uuid4(),
                email=user_email,
                name=user_info['name'],
                image=user_info.get('picture', ''),
                provider='GOOGLE'
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)
            user_id = user.id

        access_token = self.create_access_token(user_email, user_id)
        refresh_token = self.create_refresh_token(user_email, user_id)

        return access_token, refresh_token

    async def exchange_code_for_token(self, code: str):
        token_url = "https://oauth2.googleapis.com/token"
        data = {
            'code': code,
            'client_id': Config.GOOGLE_CLIENT_ID,
            'client_secret': Config.GOOGLE_CLIENT_SECRET,
            'redirect_uri': Config.REDIRECT_URI,
            'grant_type': 'authorization_code'
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)
            response_data = response.json()
            if response.status_code != 200:
                raise HTTPException(status_code=HTTP_400_BAD_REQUEST, detail=response_data.get('error', 'Error exchanging code for token'))
            return response_data

    async def get_user_info(self, access_token: str):
        user_info_url = "https://www.googleapis.com/oauth2/v3/userinfo"
        async with httpx.AsyncClient() as client:
            response = await client.get(user_info_url, headers={"Authorization": f"Bearer {access_token}"})
            if response.status_code != 200:
                raise HTTPException(status_code=HTTP_400_BAD_REQUEST, detail="Error fetching user info")
            return response.json()

    def create_access_token(self, email: str, user_id: str):
        payload = {"sub": email, "uId": str(user_id)}
        token = jwt.encode(payload, Config.SECRET_KEY, algorithm="HS256")
        return token

    def create_refresh_token(self, email: str, user_id: str):
        payload = {"sub": email, "uId": str(user_id)}
        token = jwt.encode(payload, Config.SECRET_KEY, algorithm="HS256")
        return token