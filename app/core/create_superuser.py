import asyncio
from passlib.context import CryptContext
from app.core.config import settings
from app.models.user import User as UserModel
from app.core.database import AsyncSessionLocal

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def create_superuser():
    async with AsyncSessionLocal() as session:
        # check if user exists
        from sqlalchemy import select
        result = await session.execute(select(UserModel).where(UserModel.email == settings.FIRST_SUPERUSER))
        user = result.scalars().first()
        if user:
            print("Superuser already exists")
            return

        hashed_password = pwd_context.hash(settings.FIRST_SUPERUSER_PASSWORD)
        new_user = UserModel(
            email=settings.FIRST_SUPERUSER,
            hashed_password=hashed_password,
            full_name="Administrator",
            is_active=True,
            is_superuser=True,
        )
        session.add(new_user)
        await session.commit()
        print("Created superuser:", settings.FIRST_SUPERUSER)


if __name__ == '__main__':
    asyncio.run(create_superuser())
