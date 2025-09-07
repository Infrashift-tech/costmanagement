
import logging
from typing import List, Optional
from sqlmodel import select
import uuid

from sqlalchemy.exc import SQLAlchemyError
from src.auth.service import AuthService
from src.db.organization import Organization
from src.db.userorganization import UserOrganization
from src.model.userorganizationmodel import UserOrganizationModel  # Define this model in your db/models.py

logger = logging.getLogger("azure.subscription")
logger.setLevel(logging.INFO)
auth = AuthService()

class OrganizationService:
    def __init__(self, session):
        self.session = session

    async def save_organization_user(
        self,
        orgnization_name: str,
        user_full_name: str,
        default_provider: str,
        user_id: uuid.UUID
    ) -> List[dict]:
        try:
            # Save orgnization
            org_id = await self._save_organization(orgnization_name)
            if org_id:
                await self._save_user_organization(org_id, user_id)
        except Exception as e:
            logger.error(f"Failed to save organization details: {e}", exc_info=True)
            raise

    async def _save_organization(self, orgnization_name: str) -> uuid.UUID:
        try:
            organization = Organization(
                id=uuid.uuid4(),
                name=orgnization_name
            )
            self.session.add(organization)
            await self.session.commit()
            await self.session.refresh(organization)  # Ensure the ID is populated
            return organization.id
        except Exception as db_err:
            await self.session.rollback()
            logger.error(f"DB error saving organization: {db_err}", exc_info=True)
            raise

    async def _save_user_organization(self, org_id: uuid.UUID, user_id: uuid.UUID) -> uuid.UUID:
        try:
            user_organization = UserOrganization(
                user_id=user_id.id,
                organization_id=org_id
            )
            self.session.add(user_organization)
            await self.session.commit()
        except Exception as db_err:
            await self.session.rollback()
            logger.error(f"DB error saving organization: {db_err}", exc_info=True)
            raise

    async def is_organization_exist(self, org_name: str, session):
        org = await self.get_org_by_name(org_name, session)
        return org is not None

    async def get_org_by_name(self, org_name: str, session):
        statement = select(Organization).where(Organization.name == org_name)
        result = await session.execute(statement)
        return result.scalars().first()
 