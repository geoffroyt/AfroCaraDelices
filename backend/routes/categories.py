from fastapi import APIRouter, HTTPException, status, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timezone
from typing import List

from db.database import get_db
from models.category import Category, CategoryCreate, CategoryResponse
from models.restaurant import Restaurant
from models.plat import Plat
from services.auth_service import AuthService

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_db)
):
    """Create a new category for a restaurant"""
    # Extract user ID from token
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    token = authorization.split(" ")[1]
    payload = AuthService.decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    user_id = payload.get("sub")
    
    # Verify restaurant ownership
    restaurant = await db.scalar(
        select(Restaurant).where(
            Restaurant.id == category_data.restaurant_id,
            Restaurant.owner_id == user_id
        )
    )
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to add categories to this restaurant"
        )
    
    # Check if category already exists for this restaurant
    existing = await db.scalar(
        select(Category).where(
            Category.name == category_data.name,
            Category.restaurant_id == category_data.restaurant_id
        )
    )
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category already exists"
        )
    
    # Create category
    category = Category(
        name=category_data.name,
        description=category_data.description,
        restaurant_id=category_data.restaurant_id
    )
    
    db.add(category)
    await db.commit()
    await db.refresh(category)
    
    return CategoryResponse(**category.to_dict())

@router.get("", response_model=List[CategoryResponse])
async def get_categories(
    restaurant_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get all categories for a restaurant"""
    query = select(Category).where(Category.restaurant_id == restaurant_id)
    result = await db.execute(query)
    categories = result.scalars().all()
    
    return [CategoryResponse(**category.to_dict()) for category in categories]

@router.delete("/{category_id}")
async def delete_category(
    category_id: str,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_db)
):
    """Delete a category"""
    # Extract user ID from token
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    token = authorization.split(" ")[1]
    payload = AuthService.decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    user_id = payload.get("sub")
    
    # Get category with restaurant info
    category = await db.scalar(
        select(Category).join(Restaurant).where(Category.id == category_id)
    )
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Verify ownership
    if category.restaurant.owner_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this category"
        )
    
    # Check if category has dishes
    dish_count = await db.scalar(
        select(func.count(Plat.id)).where(Plat.category_id == category_id)
    )
    
    if dish_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete category with existing dishes"
        )
    
    # Delete category
    await db.delete(category)
    await db.commit()
    
    return {"message": "Category deleted successfully"}