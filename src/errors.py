from typing import Any, Callable
from fastapi import Request, FastAPI, status
from fastapi.responses import JSONResponse

# Base class for custom exceptions
class CustomExceptions(Exception):
    """This is the Base class for all the errors in the server."""
    pass

# Specific custom exceptions
class NotAuthenticated(CustomExceptions):
    """User is not authenticated."""
    pass

class InvalidToken(CustomExceptions):
    """Provided token is invalid. Relogin required."""
    pass

class UserNotFound(CustomExceptions):
    """User not found in the database."""
    pass

class GoogleAuthError(CustomExceptions):
    """Error occurred during Google authentication."""
    pass

# Factory to create an exception handler
def create_exception_handler(status_code: int, detail: Any) -> Callable[[Request, Exception], JSONResponse]:
    async def exception_handler(request: Request, exc: CustomExceptions):
        return JSONResponse(
            content={"error": detail},
            status_code=status_code
        )
    return exception_handler

# Register all custom exceptions with FastAPI
def register_all_exceptions(app: FastAPI):
    app.add_exception_handler(
        NotAuthenticated,
        create_exception_handler(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in to access this resource."
        )
    )
    app.add_exception_handler(
        InvalidToken,
        create_exception_handler(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Provided token is invalid. Please re-login."
        )
    )
    app.add_exception_handler(
        UserNotFound,
        create_exception_handler(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )
    )
    app.add_exception_handler(
        GoogleAuthError,
        create_exception_handler(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An error occurred during Google authentication."
        )
    )