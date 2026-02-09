from fastapi import FastAPI
from src.middleware import register_middleware
from src.errors import register_all_exceptions
from src.auth.routes import auth_router
from src.routes.orgroutes import router as org_router

version = "v1"

app = FastAPI(
    title="Cloud OPS FastAPI",
    description="Cloud OPS FastAPI",
    version="1.0.0",
)

register_middleware(app)
register_all_exceptions(app)
app.include_router(auth_router, prefix="/api", tags=["Authentication"])
app.include_router(org_router, prefix="/api", tags=["Organization"])

@app.get("/")
def test_route():
    return {"message": "server up and running !!"}