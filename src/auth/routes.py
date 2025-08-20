from fastapi import APIRouter, status, Response, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse
from src.config import Config
from src.db.main import sessionInstance
from src.auth.service import AuthService
from src.db.user import User
from httpx import AsyncClient

auth_router = APIRouter()
auth_service = AuthService()

cookieOptions = {
    "httponly": True,
    "secure": False,  # Set to True in production with HTTPS
    "samesite": "none",
    "domain": "localhost"  # Replace with your domain in production
}

@auth_router.post("/createuser")
async def create_user(user: User, session: sessionInstance):
    user_data = await auth_service.get_user_by_email(user.email, session)
    try:
        if not user_data:
            # Create a new user in the database (you may want to create a user model for this)
            user = await auth_service.create_user(user, session)
            return JSONResponse(content={"message": "User created successfully."}, status_code=status.HTTP_201_CREATED)
        return JSONResponse(content={"message": "User already exists."}, status_code=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return JSONResponse(content={"message": f"User already exists. {e}"}, status_code=status.HTTP_400_BAD_REQUEST)

@auth_router.post("/login")
async def login(user: User, session: sessionInstance):
    res = await auth_service.validate_credentials(user, session)
    if(res):
        accessToken = auth_service.create_access_token(user.email)
        refreshToken = auth_service.create_refresh_token(user.email)
        user_data = {
            "email": user.email,
        }
        return JSONResponse(content={ "accessToken": accessToken, "refreshToken": refreshToken, "user": user_data }, status_code=status.HTTP_200_OK)
    return JSONResponse(content={"message": "Invalid credentials"}, status_code=status.HTTP_400_BAD_REQUEST)

@auth_router.get("/google")
async def login_via_google():
    auth_url = f"https://accounts.google.com/o/oauth2/auth?client_id={Config.GOOGLE_CLIENT_ID}&redirect_uri={Config.REDIRECT_URI}&scope=profile email&response_type=code&include_granted_scopes=true&access_type=offline"
    return JSONResponse(content={"auth_url": auth_url}, status_code=status.HTTP_200_OK)
    # return RedirectResponse(auth_url)

@auth_router.get("/google/callback")
async def auth_via_google(code: str, session: sessionInstance):
    async with AsyncClient() as client:
        token_response = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": Config.GOOGLE_CLIENT_ID,
                "client_secret": Config.GOOGLE_CLIENT_SECRET,
                "redirect_uri": Config.REDIRECT_URI,
                "grant_type": "authorization_code",
            },
        )
        token_data = token_response.json()

        if "error" in token_data:
            return JSONResponse(content={"error": token_data["error"]}, status_code=status.HTTP_400_BAD_REQUEST)

        access_token = token_data["access_token"]
        user_info_response = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        user_info = user_info_response.json()

        user_email = user_info.get("email")
        user_name = user_info.get("name")
        picture = user_info.get("picture")

        # Check if the user exists in your database
        # If not, create a new user entry
        user_data = await auth_service.get_user_by_email(user_email, session)
        if not user_data:
            # Create a new user in the database (you may want to create a user model for this)
            user_data = await auth_service.create_google_user(user_email, user_name, picture, session)
            # return JSONResponse(content={"message": "User created successfully."}, status_code=status.HTTP_201_CREATED)
        
        user = await auth_service.get_user_by_email(user_email, session)

        # If user exists, create access and refresh tokens
        access_token = auth_service.create_access_token(user_email)
        refresh_token = auth_service.create_refresh_token(user_email)
        response = JSONResponse(content={"message": "Login Successful"})
        response.set_cookie(key="access_token", value=access_token, **cookieOptions)
        response.set_cookie(key="refresh_token", value=refresh_token, **cookieOptions)
        return response