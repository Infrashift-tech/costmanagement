from fastapi import APIRouter, status, Response, Depends, Request, BackgroundTasks
from fastapi.responses import JSONResponse, RedirectResponse
from src.config import Config
from sqlmodel import select, and_
from src.model.userorganizationmodel import UserOrganizationModel, TenantConfigurationModel
from src.db.main import sessionInstance
from src.db.userorganization import UserOrganization
from src.db.tenant import Tenant
from src.auth.dependencies import current_user_data
from src.auth.service import AuthService
from src.api.organization import OrganizationService
from src.api.subscriptionservice import AzureSubscriptionService
from src.db.user import User
from httpx import AsyncClient
from pydantic import BaseModel
import random
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from utils.globals import UserRole

class EmailVerificationRequest(BaseModel):
    email: str
    otp: str

class ResendVerificationRequest(BaseModel):
    email: str

class SendVerificationRequest(BaseModel):
    email: str

# Store OTP and its expiry (in production, use Redis or database)
otp_store = {}
auth_router = APIRouter()
auth_service = AuthService()

cookieOptions = {
    "httponly": True,
    "secure": False,  # Set to True in production with HTTPS
    "samesite": "none",
    "domain": "localhost"  # Replace with your domain in production
}

def send_verification_email(email: str, otp: str):
    """Send verification email with OTP"""
    try:
        sender_email = Config.SMTP_USER
        sender_password = Config.SMTP_PASSWORD

        # Create message container
        message = MIMEMultipart("alternative")
        message["From"] = sender_email
        message["To"] = email
        message["Subject"] = "Verify Your Email Address"

        # Plain text version
        text = f"""
        Hello,

        Your verification code is: {otp}

        This code will expire in 30 minutes.

        If you did not request this, please ignore this email.
        """

        # HTML version
        html = f"""
        <html>
            <body>
                <p>Hello,</p>
                <p>Your verification code is: <b>{otp}</b></p>
                <p>This code will expire in <b>30 minutes</b>.</p>
                <p>If you did not request this, please ignore this email.</p>
            </body>
        </html>
        """

        # Attach both versions
        part1 = MIMEText(text, "plain")
        part2 = MIMEText(html, "html")
        message.attach(part1)
        message.attach(part2)

        # Send email
        with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(message)

        print(f"Verification email sent to {email}")

    except Exception as e:
        print(f"❌ Failed to send email: {str(e)}")
        raise

def generate_otp() -> str:
    """Generate a 6-digit OTP"""
    return ''.join(random.choices('0123456789', k=6))

@auth_router.post("/verify-email")
# async def verify_email(request: EmailVerificationRequest):
async def verify_email(request: EmailVerificationRequest, session: sessionInstance):
    email = request.email
    user_otp = request.otp
    
    # if email not in otp_store:
    #     return JSONResponse(
    #         content={"success": False, "message": "No verification code found for this email"},
    #         status_code=status.HTTP_400_BAD_REQUEST
    #     )


    # Get user from database
    statement = select(User).where(User.email == email)
    result = await session.execute(statement)
    user = result.scalars().first()
    if not user or not user.otp:
            return JSONResponse(
            content={"success": False, "message": "No verification code found for this email"},
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # stored_data = otp_store[email]
    # if datetime.now() > stored_data["expiry"]:
    #     del otp_store[email]
    #     return JSONResponse(
    #         content={"success": False, "message": "Verification code has expired"},
    #         status_code=status.HTTP_400_BAD_REQUEST
    #     )

    
    if datetime.now() > user.otp_expiry:
        # Clear expired OTP
        user.otp = None
        user.otp_expiry = None
        await session.commit()
        return JSONResponse(
        content={"success": False, "message": "Verification code has expired"},
        status_code=status.HTTP_400_BAD_REQUEST
        )
    

    # if stored_data["otp"] != user_otp:
    if user.otp != user_otp:
        return JSONResponse(
            content={"success": False, "message": "Invalid verification code"},
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # Clear the OTP after successful verification
    # del otp_store[email]


    # Mark email as verified and clear OTP
    user.email_verified = True
    user.otp = None
    user.otp_expiry = None
    await session.commit()

    
    return JSONResponse(
        content={
            "data": {
                "success": True,
                "message": "Email verified successfully"
                }
        },
        status_code=status.HTTP_200_OK
    )


@auth_router.post("/send-verification")
async def send_verification(
    request: SendVerificationRequest,
    background_tasks: BackgroundTasks,
    session: sessionInstance
):
    """Send initial verification email after user creation"""
    email = request.email
    
    # Verify user exists
    # db_user = await auth_service.get_user_by_email(email, session)
    # if not db_user:
    #     return JSONResponse(
    #         content={"success": False, "message": "User not found"},
    #         status_code=status.HTTP_404_NOT_FOUND
    #     )
    

    # Get user from database
    statement = select(User).where(User.email == email)
    result = await session.execute(statement)
    user = result.scalars().first()
    if not user:
        return JSONResponse(
            content={"success": False, "message": "User not found"},
            status_code=status.HTTP_404_NOT_FOUND
        )
    

    # Generate new OTP
    otp = generate_otp()
    print(f"Generated OTP: {otp}")
    expiry = datetime.now() + timedelta(minutes=30)
    
    # Store OTP with expiry
    # otp_store[email] = {
    #     "otp": otp,
    #     "expiry": expiry
    # }
    
    # Store OTP in database
    user.otp = otp
    user.otp_expiry = expiry
    await session.commit()


    # Log OTP store contents for debugging
    # print("\n📧 OTP Store contents:")
    # for email_key, data in otp_store.items():
    #     print(f"Email: {email_key}")
    #     print(f"OTP: {data['otp']}")
    #     print(f"Expiry: {data['expiry']}")
    #     print("-" * 50)


    # Log OTP details for debugging
    print("\n📧 OTP Details:")
    print(f"Email: {email}")
    print(f"OTP: {otp}")
    print(f"Expiry: {expiry}")
    print("-" * 50)

    
    # Send email in background
    background_tasks.add_task(send_verification_email, email, otp)
    
    return JSONResponse(
        content={"success": True, "message": "Verification code sent successfully"},
        status_code=status.HTTP_200_OK
    )

@auth_router.post("/resend-verification")
async def resend_verification(
    request: ResendVerificationRequest,
    # background_tasks: BackgroundTasks
    background_tasks: BackgroundTasks,
    session: sessionInstance
):
    email = request.email

    # Get user from database
    statement = select(User).where(User.email == email)
    result = await session.execute(statement)
    user = result.scalars().first()
    
    if not user:
        return JSONResponse(
            content={"success": False, "message": "User not found"},
            status_code=status.HTTP_404_NOT_FOUND
        )
    
    if user.email_verified:
        return JSONResponse(
            content={"success": False, "message": "Email is already verified"},
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # Generate new OTP
    otp = generate_otp()
    expiry = datetime.now() + timedelta(minutes=30)
    
    # Store OTP with expiry
    # otp_store[email] = {
    #     "otp": otp,
    #     "expiry": expiry
    # }
    

    # Store OTP in database
    user.otp = otp
    user.otp_expiry = expiry
    await session.commit()


    # Send email in background
    background_tasks.add_task(send_verification_email, email, otp)
    
    return JSONResponse(
        content={"success": True, "message": "Verification code sent successfully"},
        status_code=status.HTTP_200_OK
    )

@auth_router.get("/listusers")
async def list_users(createdBy: str, session: sessionInstance):
    try:
        print(f"Fetching users for creator: {createdBy}")
        
        # First get the creator's user record
        creator_query = select(User).where(User.email == createdBy)
        creator_result = await session.execute(creator_query)
        creator = creator_result.scalars().first()
        
        if not creator:
            print(f"Creator not found: {createdBy}")
            return JSONResponse(
                content={"users": []},
                status_code=status.HTTP_200_OK
            )

        # Get creator's organization through UserOrganization table
        org_query = select(UserOrganization).where(UserOrganization.user_id == creator.id)
        org_result = await session.execute(org_query)
        user_org = org_result.scalars().first()
        
        if not user_org:
            print(f"No organization found for user: {createdBy}")
            return JSONResponse(
                content={"users": []},
                status_code=status.HTTP_200_OK
            )
        
        print(f"Found creator's organization: {user_org.organization_id}")

        # Get all users in the same organization through UserOrganization table
        org_users_query = (
            select(User)
            .join(UserOrganization, User.id == UserOrganization.user_id)
            .where(UserOrganization.organization_id == user_org.organization_id)
        )
        users_result = await session.execute(org_users_query)
        users = users_result.scalars().all()
        
        print(f"Found {len(list(users)) if users else 0} users in organization")
        
        # Format user data for response
        user_list = [{
            "id": str(user.id),
            "email": user.email,
            "firstname": user.firstname or "",
            "lastname": user.lastname or "",
            "role": user.role if user.role in ["Admin", "Editor", "Reader"] else "Reader",
            "status": "Active",  # Default to Active as per frontend logic
            "provider": user.provider.value if user.provider else "CREDENTIALS",
            "organizationId": str(user_org.organization_id),  # Use the actual organization ID
            "image": user.image or "",
            "email_verified": bool(user.email_verified)
        } for user in users]
        
        print("Sending response with users:", user_list)
        
        # Always return with users key, even if empty
        return JSONResponse(
            content={"data": user_list},
            status_code=status.HTTP_200_OK
        )
        
    except Exception as e:
        print(f"Error fetching users: {str(e)}")
        return JSONResponse(
            content={"message": f"Error fetching users: {str(e)}"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@auth_router.post("/createuser")
async def create_user(user: User, session: sessionInstance):
    user_data = await auth_service.get_user_by_email(user.email, session)
    try:
        if not user_data:
            # Create a new user in the database (you may want to create a user model for this)
            user.role = UserRole.ADMIN.value
            user = await auth_service.create_user(user, session)
            if user is not None:
                accessToken = auth_service.create_access_token(user.email, user.id)
                refreshToken = auth_service.create_refresh_token(user.email, user.id)
                user_data = {
                    "email": user.email,
                }
                return JSONResponse(content={"message": "User created successfully.", "accessToken": accessToken, "refreshToken": refreshToken, "user": user_data }, status_code=status.HTTP_201_CREATED)
            else:
                return JSONResponse(content={"message": "Error creating user."}, status_code=status.HTTP_400_BAD_REQUEST)
        return JSONResponse(content={"message": "User already exists."}, status_code=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return JSONResponse(content={"message": f"Error creating user. {e}"}, status_code=status.HTTP_400_BAD_REQUEST)
    
@auth_router.post("/addusers")
async def add_user(user: User, session: sessionInstance, current_user: current_user_data):
    try:
        # First check if the user already exists
        existing_user = await auth_service.get_user_by_email(user.email, session)
        if existing_user:
            return JSONResponse(content={"message": "User already exists."}, status_code=status.HTTP_400_BAD_REQUEST)

        # Since we're using current_user, we already have the creator's info
        creator = await auth_service.get_user_by_email(current_user.email, session)
        if not creator:
            return JSONResponse(content={"message": "Creator account not found."}, status_code=status.HTTP_404_NOT_FOUND)

        # Get creator's organization
        org_query = select(UserOrganization).where(UserOrganization.user_id == creator.id)
        org_result = await session.execute(org_query)
        user_org = org_result.scalars().first()
        
        if not user_org:
            return JSONResponse(content={"message": "Creator's organization not found."}, status_code=status.HTTP_404_NOT_FOUND)

        # Create the new user
        new_user = await auth_service.create_user(user, session)
        if not new_user:
            return JSONResponse(content={"message": "Error creating user."}, status_code=status.HTTP_400_BAD_REQUEST)

        # Add new user to the same organization
        new_user_org = UserOrganization(user_id=new_user.id, organization_id=user_org.organization_id)
        session.add(new_user_org)
        await session.commit()

        # Return success message with refresh flag
        return JSONResponse(
            content={
                "message": "User created successfully.",
                "shouldRefresh": True,
                "refreshPath": "/users"
            }, 
            status_code=status.HTTP_201_CREATED
        )
        
    except Exception as e:
        return JSONResponse(content={"message": f"Error creating user: {str(e)}"}, status_code=status.HTTP_400_BAD_REQUEST)

@auth_router.post("/saveuserorganization")
async def create_user_organization(org: UserOrganizationModel, session: sessionInstance, user: current_user_data):
    org_service = OrganizationService(session)
    #org.uid = user.id
    is_org_exists = await org_service.is_organization_exist(org.organization, session)
    try:
        if not is_org_exists:
            # Create a new user in the database (you may want to create a user model for this)
            res = await org_service.save_organization_user(org.organization, org.name, org.provider, user)
            return JSONResponse(content={"message": "Organization created successfully."}, status_code=status.HTTP_201_CREATED)
        return JSONResponse(content={"message": "Organization already exists."}, status_code=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return JSONResponse(content={"message": f"Error creating orgnization. {e}"}, status_code=status.HTTP_400_BAD_REQUEST)

@auth_router.post("/savetenantdetails")
async def save_user_account(tenant: TenantConfigurationModel, session: sessionInstance, user: current_user_data):
    azsub_service = AzureSubscriptionService(session)
    #org.uid = user.id
    # is_org_exists = await org_service.is_organization_exist(org.organization, session)
    try:
        res = await azsub_service.fetch_and_save_subscriptions(tenant, user.id)
        return JSONResponse(content={"message": "Organization created successfully."}, status_code=status.HTTP_201_CREATED)
    except Exception as e:
        return JSONResponse(content={"message": f"Error creating orgnization. {e}"}, status_code=status.HTTP_400_BAD_REQUEST)

@auth_router.post("/login")
async def login(user: User, session: sessionInstance):
    res = await auth_service.validate_credentials(user, session)
    if(res):
        accessToken = auth_service.create_access_token(user.email, res.id)
        refreshToken = auth_service.create_refresh_token(user.email, res.id)
        user_data = {
            "email": user.email,
        }
        return JSONResponse(content={ "accessToken": accessToken, "refreshToken": refreshToken, "user": user_data }, status_code=status.HTTP_200_OK)
    return JSONResponse(content={"message": "Invalid credentials"}, status_code=status.HTTP_400_BAD_REQUEST)

# @auth_router.post("/CheckUser")
# async def check_user(user: User, session: sessionInstance):
#     db_user = await auth_service.get_user_by_email(user.email, session)
#     print(db_user)
#     if not db_user:
#         return JSONResponse(
#             content={"message": "User not found"},
#             status_code=status.HTTP_404_NOT_FOUND
#         )
#     # Check if user has organization
#     user_org = await session.execute(
#         select(UserOrganization).where(UserOrganization.user_id == db_user.id)
#     )
#     org = user_org.scalars().first()
#     print(org)
#     has_organization = org is not None

#     return JSONResponse(
#         content={
#             "data": {
#                 "message": "User exists",
#                 "user": {"email": db_user.email},
#                 "hasOrganization": has_organization,
#             }
#         },
#         status_code=status.HTTP_200_OK,
#     )

@auth_router.post("/CheckUser")
async def check_user(user: User, session: sessionInstance):
    db_user = await auth_service.get_user_by_email(user.email, session)
    if not db_user:
        return JSONResponse(
            content={"message": "User not found"},
            status_code=status.HTTP_404_NOT_FOUND
        )

    # Directly check organization from joined query
    has_organization = db_user.organization_id is not None

    # Check if tenant exists (only if org exists)
    has_tenant = False
    if has_organization:
        tenant_query = await session.execute(
            select(Tenant).where(Tenant.orgnizationid == db_user.organization_id)
        )
        tenant = tenant_query.scalars().first()
        has_tenant = tenant is not None

    return JSONResponse(
        content={
            "data": {
                "message": "User exists",
                "user": {"email": db_user.email},
                "hasOrganization": has_organization,
                "hasTenant": has_tenant,
            }
        },
        status_code=status.HTTP_200_OK,
    )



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