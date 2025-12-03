from fastapi import APIRouter, HTTPException, status, Depends, Query
from models.plat import Plat, PlatCreate, PlatResponse
from typing import List, Optional
from datetime import datetime, timezone
import uuid
import json

router = APIRouter(prefix="/plats", tags=["Plats"])

async def get_db():
    from server import db
    return db

@router.get("", response_model=List[PlatResponse])
async def get_plats(
    restaurant_id: Optional[str] = None,
    category: Optional[str] = None,
    is_available: Optional[bool] = None,
    is_vegetarian: Optional[bool] = None,
    is_vegan: Optional[bool] = None,
    popular: Optional[bool] = None,
    limit: int = Query(default=50, le=100),
    skip: int = Query(default=0, ge=0),
    db = Depends(get_db)
):
    """Get list of dishes with filters"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Construire la requête SQL
            where_clauses = []
            params = []
            
            if restaurant_id:
                where_clauses.append("restaurant_id = %s")
                params.append(restaurant_id)
            
            if category:
                where_clauses.append("category = %s")
                params.append(category)
            
            if is_available is not None:
                where_clauses.append("is_available = %s")
                params.append(is_available)
            
            if is_vegetarian is not None:
                where_clauses.append("is_vegetarian = %s")
                params.append(is_vegetarian)
            
            if is_vegan is not None:
                where_clauses.append("is_vegan = %s")
                params.append(is_vegan)
            
            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
            
            # Sort by popularity or creation date
            order_by = "popular_count DESC" if popular else "created_at DESC"
            
            query = f"""
                SELECT id, restaurant_id, name, description, price, image, category,
                       is_available, is_vegetarian, is_vegan, is_spicy, allergens,
                       popular_count, preparation_time, created_at, updated_at
                FROM plats
                WHERE {where_sql}
                ORDER BY {order_by}
                LIMIT %s OFFSET %s
            """
            params.extend([limit, skip])
            
            await cursor.execute(query, tuple(params))
            rows = await cursor.fetchall()
            
            plats = []
            for row in rows:
                plat = {
                    "id": row[0],
                    "restaurant_id": row[1],
                    "name": row[2],
                    "description": row[3],
                    "price": float(row[4]) if row[4] else 0.0,
                    "image": row[5],
                    "category": row[6],
                    "is_available": row[7],
                    "is_vegetarian": row[8],
                    "is_vegan": row[9],
                    "is_spicy": row[10],
                    "allergens": json.loads(row[11]) if row[11] else [],
                    "popular_count": row[12],
                    "preparation_time": row[13],
                    "created_at": row[14],
                    "updated_at": row[15]
                }
                plats.append(plat)
            
            return plats

@router.get("/{plat_id}", response_model=PlatResponse)
async def get_plat(plat_id: str, db = Depends(get_db)):
    """Get a specific dish by ID"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                SELECT id, restaurant_id, name, description, price, image, category,
                       is_available, is_vegetarian, is_vegan, is_spicy, allergens,
                       popular_count, preparation_time, created_at, updated_at
                FROM plats
                WHERE id = %s
                """,
                (plat_id,)
            )
            row = await cursor.fetchone()
            
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Plat not found"
                )
            
            plat = {
                "id": row[0],
                "restaurant_id": row[1],
                "name": row[2],
                "description": row[3],
                "price": float(row[4]) if row[4] else 0.0,
                "image": row[5],
                "category": row[6],
                "is_available": row[7],
                "is_vegetarian": row[8],
                "is_vegan": row[9],
                "is_spicy": row[10],
                "allergens": json.loads(row[11]) if row[11] else [],
                "popular_count": row[12],
                "preparation_time": row[13],
                "created_at": row[14],
                "updated_at": row[15]
            }
            
            return plat

@router.post("", response_model=PlatResponse, status_code=status.HTTP_201_CREATED)
async def create_plat(
    plat_data: PlatCreate,
    db = Depends(get_db)
):
    """Create a new dish (restaurateur only)"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Verify restaurant exists
            await cursor.execute(
                "SELECT id FROM restaurants WHERE id = %s",
                (plat_data.restaurant_id,)
            )
            restaurant = await cursor.fetchone()
            
            if not restaurant:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Restaurant not found"
                )
            
            # TODO: Check if current user is the restaurant owner
            
            plat_id = str(uuid.uuid4())
            
            await cursor.execute(
                """
                INSERT INTO plats
                (id, restaurant_id, name, description, price, image, category,
                 is_available, is_vegetarian, is_vegan, is_spicy, allergens,
                 popular_count, preparation_time, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                """,
                (
                    plat_id,
                    plat_data.restaurant_id,
                    plat_data.name,
                    plat_data.description,
                    plat_data.price,
                    plat_data.image or None,
                    plat_data.category or None,
                    True,  # is_available
                    plat_data.is_vegetarian or False,
                    plat_data.is_vegan or False,
                    plat_data.is_spicy or False,
                    json.dumps(plat_data.allergens) if plat_data.allergens else None,
                    0,  # popular_count
                    plat_data.preparation_time or 20
                )
            )
            await conn.commit()
            
            # Récupérer le plat créé
            await cursor.execute(
                """
                SELECT id, restaurant_id, name, description, price, image, category,
                       is_available, is_vegetarian, is_vegan, is_spicy, allergens,
                       popular_count, preparation_time, created_at, updated_at
                FROM plats
                WHERE id = %s
                """,
                (plat_id,)
            )
            row = await cursor.fetchone()
            
            plat = {
                "id": row[0],
                "restaurant_id": row[1],
                "name": row[2],
                "description": row[3],
                "price": float(row[4]) if row[4] else 0.0,
                "image": row[5],
                "category": row[6],
                "is_available": row[7],
                "is_vegetarian": row[8],
                "is_vegan": row[9],
                "is_spicy": row[10],
                "allergens": json.loads(row[11]) if row[11] else [],
                "popular_count": row[12],
                "preparation_time": row[13],
                "created_at": row[14],
                "updated_at": row[15]
            }
            
            return plat

@router.put("/{plat_id}", response_model=PlatResponse)
async def update_plat(
    plat_id: str,
    plat_data: PlatCreate,
    db = Depends(get_db)
):
    """Update a dish (restaurant owner only)"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Check if plat exists
            await cursor.execute(
                "SELECT id FROM plats WHERE id = %s",
                (plat_id,)
            )
            existing = await cursor.fetchone()
            
            if not existing:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Plat not found"
                )
            
            # TODO: Check if current user is the restaurant owner
            
            # Update plat
            await cursor.execute(
                """
                UPDATE plats
                SET name = %s, description = %s, price = %s, image = %s,
                    category = %s, is_vegetarian = %s, is_vegan = %s,
                    is_spicy = %s, allergens = %s, preparation_time = %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (
                    plat_data.name,
                    plat_data.description,
                    plat_data.price,
                    plat_data.image or None,
                    plat_data.category or None,
                    plat_data.is_vegetarian or False,
                    plat_data.is_vegan or False,
                    plat_data.is_spicy or False,
                    json.dumps(plat_data.allergens) if plat_data.allergens else None,
                    plat_data.preparation_time or 20,
                    plat_id
                )
            )
            await conn.commit()
            
            # Get updated plat
            await cursor.execute(
                """
                SELECT id, restaurant_id, name, description, price, image, category,
                       is_available, is_vegetarian, is_vegan, is_spicy, allergens,
                       popular_count, preparation_time, created_at, updated_at
                FROM plats
                WHERE id = %s
                """,
                (plat_id,)
            )
            row = await cursor.fetchone()
            
            plat = {
                "id": row[0],
                "restaurant_id": row[1],
                "name": row[2],
                "description": row[3],
                "price": float(row[4]) if row[4] else 0.0,
                "image": row[5],
                "category": row[6],
                "is_available": row[7],
                "is_vegetarian": row[8],
                "is_vegan": row[9],
                "is_spicy": row[10],
                "allergens": json.loads(row[11]) if row[11] else [],
                "popular_count": row[12],
                "preparation_time": row[13],
                "created_at": row[14],
                "updated_at": row[15]
            }
            
            return plat

@router.delete("/{plat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_plat(plat_id: str, db = Depends(get_db)):
    """Delete a dish (restaurant owner only)"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "DELETE FROM plats WHERE id = %s",
                (plat_id,)
            )
            await conn.commit()
            
            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Plat not found"
                )
            
            return None

@router.patch("/{plat_id}/toggle-available", response_model=PlatResponse)
async def toggle_plat_availability(
    plat_id: str,
    db = Depends(get_db)
):
    """Toggle dish availability"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Get current status
            await cursor.execute(
                "SELECT is_available FROM plats WHERE id = %s",
                (plat_id,)
            )
            row = await cursor.fetchone()
            
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Plat not found"
                )
            
            new_status = not row[0]
            
            # Update status
            await cursor.execute(
                "UPDATE plats SET is_available = %s, updated_at = NOW() WHERE id = %s",
                (new_status, plat_id)
            )
            await conn.commit()
            
            # Get updated plat
            await cursor.execute(
                """
                SELECT id, restaurant_id, name, description, price, image, category,
                       is_available, is_vegetarian, is_vegan, is_spicy, allergens,
                       popular_count, preparation_time, created_at, updated_at
                FROM plats
                WHERE id = %s
                """,
                (plat_id,)
            )
            row = await cursor.fetchone()
            
            plat = {
                "id": row[0],
                "restaurant_id": row[1],
                "name": row[2],
                "description": row[3],
                "price": float(row[4]) if row[4] else 0.0,
                "image": row[5],
                "category": row[6],
                "is_available": row[7],
                "is_vegetarian": row[8],
                "is_vegan": row[9],
                "is_spicy": row[10],
                "allergens": json.loads(row[11]) if row[11] else [],
                "popular_count": row[12],
                "preparation_time": row[13],
                "created_at": row[14],
                "updated_at": row[15]
            }
            
            return plat
