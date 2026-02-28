from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, organizations, integrations, chat, knowledge, insights, ingestion

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["organizations"])
api_router.include_router(integrations.router, prefix="/integrations", tags=["integrations"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge"])
api_router.include_router(insights.router, prefix="/insights", tags=["insights"])
api_router.include_router(ingestion.router, prefix="/ingestion", tags=["ingestion"])
