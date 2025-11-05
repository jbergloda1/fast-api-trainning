from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, select
from sqlalchemy.sql import func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import Base
from app.core.security import verify_password

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    @classmethod
    async def authenticate(cls, db: AsyncSession, *, email: str, password: str) -> "User":
        """Try to authenticate the user."""
        stmt = select(cls).where(cls.email == email)
        result = await db.execute(stmt)
        user = result.scalars().first()
        
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user