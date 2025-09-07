
import logging
import uuid
from typing import List, Optional

from azure.identity.aio import ClientSecretCredential
from azure.mgmt.resource.subscriptions.aio import SubscriptionClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from src.model.userorganizationmodel import TenantConfigurationModel
from src.db.tenant import Tenant
from src.db.subscription import Subscription  # Define this model in your db/models.py

logger = logging.getLogger("azure.subscription")
logger.setLevel(logging.INFO)

class AzureSubscriptionService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def fetch_and_save_subscriptions(
        self,
        tenant: TenantConfigurationModel,
        org_id: str
    ) -> List[dict]:
        try:
            # Authenticate with Azure
            credential = ClientSecretCredential(
                tenant_id=tenant.tenant_id,
                client_id=tenant.client_id,
                client_secret=tenant.client_secret
            )
            sub_client = SubscriptionClient(credential)
            if sub_client is not None:
                tenant_id = await self._save_tenant(tenant, org_id)
                if tenant_id:
                    subscriptions = []
                    async for sub in sub_client.subscriptions.list():
                        sub_data = {
                            "subscription_id": sub.subscription_id,
                            "display_name": sub.display_name,
                            "state": sub.state,
                            "user_email": "",
                            "orgnizationid": org_id
                        }
                        subscriptions.append(sub_data)
                        # Save to DB
                        await self._save_subscription(sub_data)
                    await credential.close()
                    await sub_client.close()
                    logger.info(f"Fetched and saved {len(subscriptions)} subscriptions")
                    return subscriptions
                else:
                    logger.error(f"Error saving tenant: {e}", exc_info=True)
                    raise
            else:
                logger.error(f"Invalid tenant details: {e}", exc_info=True)
                raise
        except Exception as e:
            logger.error(f"Failed to fetch Azure subscriptions: {e}", exc_info=True)
            raise

    async def _save_tenant(self, tenant: TenantConfigurationModel, org_id: str) -> uuid.UUID:
        try:
            tenant = Tenant(
                tenant_id=tenant.tenant_id,
                client_id=tenant.client_id,
                client_secret=tenant.client_secret,
                orgnizationid = org_id
            )
            self.session.add(tenant)
            await self.session.commit()
            await self.session.refresh(tenant)
            return tenant.id
        except SQLAlchemyError as db_err:
            await self.session.rollback()
            logger.error(f"DB error saving subscription: {db_err}", exc_info=True)
            raise

    async def _save_subscription(self, sub_data: dict):
        try:
            subscription = Subscription(
                subscription_id=sub_data["subscription_id"],
                display_name=sub_data["display_name"],
                state=sub_data["state"],
                user_email=sub_data["user_email"],
                orgnizationid=sub_data["orgnizationid"]
            )
            self.session.add(subscription)
            await self.session.commit()
        except SQLAlchemyError as db_err:
            await self.session.rollback()
            logger.error(f"DB error saving subscription: {db_err}", exc_info=True)
            raise

# Example SQLAlchemy model for Subscription (put in src/db/models.py)
# from sqlalchemy import Column, String
# from sqlalchemy.ext.declarative import declarative_base
# Base = declarative_base()
# class Subscription(Base):
#     __tablename__ = "subscriptions"
#     id = Column(String, primary_key=True, index=True)
#     subscription_id = Column(String, unique=True, index=True)
#     display_name = Column(String)
#     state = Column(String)
#     user_email = Column(String)