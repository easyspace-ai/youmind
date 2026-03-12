"""Database configuration"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

# Create async engine
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
)

# Create async session factory
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


async def get_db():
    """Dependency for getting database session"""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Ensure default root user exists with initial credits
    from sqlalchemy import select
    from app.models.models import User
    from app.core.security import get_password_hash, verify_password
    import datetime

    async with async_session() as session:
        result = await session.execute(select(User).where(User.username == "root"))
        root_user = result.scalar_one_or_none()
        if not root_user:
            # 创建 root 用户，默认 10000 积分
            root_user = User(
                username="root",
                email="root@youmind.local",
                hashed_password=get_password_hash("1234"),
                subscription_plan="pro",  # 默认 pro 计划
                credits_balance=10000,    # 默认 10000 积分 (¥100)
                credits_used=0,
                created_at=datetime.datetime.utcnow(),
            )
            session.add(root_user)
            await session.commit()
            print("✅ Created root user with 10000 credits (password: 1234)")
        else:
            # 确保密码正确
            if not verify_password("1234", root_user.hashed_password):
                root_user.hashed_password = get_password_hash("1234")
            # 如果余额为初始值，补充积分
            if root_user.credits_balance == 100:
                root_user.credits_balance = 10000
                root_user.subscription_plan = "pro"
            await session.commit()