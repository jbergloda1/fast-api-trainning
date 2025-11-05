from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.schemas.user import User, UserCreate, UserUpdate
from app.api.deps import get_current_user, get_current_active_superuser
from app.models.user import User as UserModel
from sqlalchemy import select
from passlib.context import CryptContext

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@router.post("/", response_model=User)
async def create_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_in: UserCreate,
    current_user: UserModel = Depends(get_current_active_superuser)
):
    user = await db.execute(select(UserModel).where(UserModel.email == user_in.email))
    if user.scalars().first():
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system."
        )
    db_user = UserModel(
        email=user_in.email,
        hashed_password=pwd_context.hash(user_in.password),
        full_name=user_in.full_name,
        is_superuser=user_in.is_superuser,
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

@router.get("/", response_model=List[User])
async def read_users(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: UserModel = Depends(get_current_active_superuser)
):
    users = await db.execute(select(UserModel).offset(skip).limit(limit))
    return users.scalars().all()

@router.get("/{user_id}", response_model=User)
async def read_user(
    user_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user = await db.execute(select(UserModel).where(UserModel.id == user_id))
    db_user = user.scalars().first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@router.put("/{user_id}", response_model=User)
async def update_user(
    user_id: int,
    user_in: UserUpdate,
    current_user: UserModel = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    user = await db.execute(select(UserModel).where(UserModel.id == user_id))
    db_user = user.scalars().first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_in.dict(exclude_unset=True)
    if "password" in update_data:
        update_data["hashed_password"] = pwd_context.hash(update_data.pop("password"))
    
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    await db.commit()
    await db.refresh(db_user)
    return db_user

@router.delete("/{user_id}", response_model=User)
async def delete_user(
    user_id: int,
    current_user: UserModel = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    user = await db.execute(select(UserModel).where(UserModel.id == user_id))
    db_user = user.scalars().first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    await db.delete(db_user)
    await db.commit()
    return db_user