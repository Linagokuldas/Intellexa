import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from neo4j import AsyncGraphDatabase
import redis.asyncio as redis
from pinecone import Pinecone

from app.core.config import settings

logger = logging.getLogger(__name__)

# Database - use SQLite for development
DATABASE_URL = settings.DATABASE_URL.replace("sqlite://", "sqlite+aiosqlite://")

engine = create_async_engine(
    DATABASE_URL,
    echo=settings.DEBUG,
    future=True
)

AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

Base = declarative_base()


async def get_postgres_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# Neo4j (disabled for now)
class Neo4jConnection:
    def __init__(self):
        self.driver = None
    
    async def connect(self):
        try:
            self.driver = AsyncGraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            logger.info("Connected to Neo4j")
        except Exception as e:
            logger.warning(f"Neo4j connection failed: {e}")
    
    async def close(self):
        if self.driver:
            await self.driver.close()
            logger.info("Neo4j connection closed")
    
    async def get_session(self):
        if not self.driver:
            await self.connect()
        return self.driver.session()


neo4j_conn = Neo4jConnection()


async def get_neo4j_session():
    try:
        session = await neo4j_conn.get_session()
        try:
            yield session
        finally:
            await session.close()
    except Exception as e:
        logger.warning(f"Neo4j session failed: {e}")
        yield None


# Redis (disabled for now)
redis_client = None

try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception as e:
    logger.warning(f"Redis connection failed: {e}")


async def get_redis():
    return redis_client


# Pinecone (disabled for now)
pinecone_client = None

if settings.PINECONE_API_KEY:
    try:
        pinecone_client = Pinecone(api_key=settings.PINECONE_API_KEY)
    except Exception as e:
        logger.warning(f"Pinecone connection failed: {e}")


async def get_pinecone():
    return pinecone_client


# Initialize all databases
async def init_databases():
    # SQLite/PostgreSQL
    async with engine.begin() as conn:
        # Create tables
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("Database initialized successfully")
    
    # Neo4j (optional)
    try:
        await neo4j_conn.connect()
    except Exception as e:
        logger.warning(f"Neo4j initialization failed: {e}")
    
    # Redis (optional)
    if redis_client:
        try:
            await redis_client.ping()
            logger.info("Redis connection successful")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}")
    
    # Pinecone (optional)
    if pinecone_client:
        try:
            pinecone_client.list_indexes()
            logger.info("Pinecone connection successful")
        except Exception as e:
            logger.warning(f"Pinecone connection failed: {e}")


# Close all database connections
async def close_databases():
    await neo4j_conn.close()
    if redis_client:
        await redis_client.close()
