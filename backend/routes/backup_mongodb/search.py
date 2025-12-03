from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from typing import List, Optional

from db.database import get_db
from models.restaurant import Restaurant
from models.plat import Plat
from models.category import Category

router = APIRouter(prefix="/search", tags=["Search"])

@router.get("/restaurants")
async def search_restaurants(
    query: Optional[str] = None,
    cuisine_type: Optional[str] = None,
    min_rating: Optional[float] = None,
    db: AsyncSession = Depends(get_db)
):
    """Search restaurants"""
    search_query = select(Restaurant).where(Restaurant.is_active == True)
    
    # Apply text search
    if query:
        search_query = search_query.where(
            or_(
                Restaurant.name.ilike(f"%{query}%"),
                Restaurant.description.ilike(f"%{query}%"),
                Restaurant.cuisine_type.ilike(f"%{query}%")
            )
        )
    
    # Apply cuisine filter
    if cuisine_type:
        search_query = search_query.where(Restaurant.cuisine_type == cuisine_type)
    
    # Apply rating filter
    if min_rating:
        # Note: This would require a ratings system to be implemented
        pass
    
    result = await db.execute(search_query)
    restaurants = result.scalars().all()
    
    return [restaurant.to_dict() for restaurant in restaurants]

@router.get("/dishes")
async def search_dishes(
    query: Optional[str] = None,
    restaurant_id: Optional[str] = None,
    category_id: Optional[str] = None,
    max_price: Optional[float] = None,
    db: AsyncSession = Depends(get_db)
):
    """Search dishes"""
    search_query = select(Plat).join(Restaurant).where(
        and_(
            Plat.is_available == True,
            Restaurant.is_active == True
        )
    )
    
    # Apply text search
    if query:
        search_query = search_query.where(
            or_(
                Plat.name.ilike(f"%{query}%"),
                Plat.description.ilike(f"%{query}%")
            )
        )
    
    # Apply restaurant filter
    if restaurant_id:
        search_query = search_query.where(Plat.restaurant_id == restaurant_id)
    
    # Apply category filter
    if category_id:
        search_query = search_query.where(Plat.category_id == category_id)
    
    # Apply price filter
    if max_price:
        search_query = search_query.where(Plat.price <= max_price)
    
    result = await db.execute(search_query)
    dishes = result.scalars().all()
    
    return [dish.to_dict() for dish in dishes]

@router.get("/suggestions")
async def get_search_suggestions(
    query: str,
    db: AsyncSession = Depends(get_db)
):
    """Get search suggestions"""
    if len(query) < 2:
        return {"restaurants": [], "dishes": []}
    
    # Search restaurants
    restaurants_query = select(Restaurant).where(
        and_(
            Restaurant.is_active == True,
            or_(
                Restaurant.name.ilike(f"%{query}%"),
                Restaurant.cuisine_type.ilike(f"%{query}%")
            )
        )
    ).limit(5)
    
    result = await db.execute(restaurants_query)
    restaurants = result.scalars().all()
    
    # Search dishes
    dishes_query = select(Plat).join(Restaurant).where(
        and_(
            Plat.is_available == True,
            Restaurant.is_active == True,
            Plat.name.ilike(f"%{query}%")
        )
    ).limit(5)
    
    result = await db.execute(dishes_query)
    dishes = result.scalars().all()
    
    return {
        "restaurants": [restaurant.to_dict() for restaurant in restaurants],
        "dishes": [dish.to_dict() for dish in dishes]
    }