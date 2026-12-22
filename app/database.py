from urllib.parse import urlparse, urlunparse
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from app.config import settings


def _clean_db_url(raw_url: str) -> str:
    url = raw_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    parsed = urlparse(url)
    return urlunparse(parsed._replace(query=""))


engine = create_async_engine(
    _clean_db_url(settings.DATABASE_URL),
    connect_args={"ssl": True},
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=300,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session