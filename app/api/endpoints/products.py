from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.schemas.product import Product, ProductCreate, ProductUpdate
from app.api.deps import get_current_user
from app.models.product import Product as ProductModel
from app.models.user import User as UserModel
from sqlalchemy import select
from app.tasks.product_tasks import update_product_stock, send_low_stock_alert, test_celery_task

router = APIRouter()

@router.post("/test-celery/", response_model=dict)
async def test_celery(
    current_user: UserModel = Depends(get_current_user),
):
    """
    Test if Celery is working by running a test task.
    """
    task = test_celery_task.delay()
    return {"task_id": str(task.id)}

@router.post("/", response_model=Product)
async def create_product(
    *,
    db: AsyncSession = Depends(get_db),
    product_in: ProductCreate,
    current_user: UserModel = Depends(get_current_user)
):
    db_product = ProductModel(**product_in.dict())
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product

@router.get("/", response_model=List[Product])
async def read_products(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: UserModel = Depends(get_current_user)
):
    products = await db.execute(select(ProductModel).offset(skip).limit(limit))
    return products.scalars().all()

@router.get("/{product_id}", response_model=Product)
async def read_product(
    product_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    product = await db.execute(select(ProductModel).where(ProductModel.id == product_id))
    db_product = product.scalars().first()
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

@router.put("/{product_id}", response_model=Product)
async def update_product(
    product_id: int,
    product_in: ProductUpdate,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    product = await db.execute(select(ProductModel).where(ProductModel.id == product_id))
    db_product = product.scalars().first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    await db.commit()
    await db.refresh(db_product)
    
    # Trigger Celery tasks if stock is updated
    if "stock" in update_data:
        update_product_stock.delay(product_id, update_data["stock"])
        if update_data["stock"] < 10:  # Low stock threshold
            send_low_stock_alert.delay(product_id, update_data["stock"])
    
    return db_product

@router.delete("/{product_id}", response_model=Product)
async def delete_product(
    product_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    product = await db.execute(select(ProductModel).where(ProductModel.id == product_id))
    db_product = product.scalars().first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    await db.delete(db_product)
    await db.commit()
    return db_product