from pydantic import BaseModel, EmailStr
from typing import Optional

class UserOrganizationModel(BaseModel):
    uid: str
    name: str
    organization: str
    provider: str

class TenantConfigurationModel(BaseModel):
    client_id: str
    client_secret: str
    tenant_id: str