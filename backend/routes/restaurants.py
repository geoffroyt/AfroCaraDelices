from fastapi import APIRouter, HTTPException, status, Depends, Query
from models.restaurant import Restaurant, RestaurantCreate, RestaurantResponse
from models.user import UserRole
from typing import List, Optional
from datetime import datetime, timezone
import uuid
import json

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])

async def get_db():
    from server import db
    return db

@router.get("", response_model=List[RestaurantResponse])
async def get_restaurants(
    category: Optional[str] = None,
    is_open: Optional[bool] = None,
    min_rating: Optional[float] = None,
    search: Optional[str] = None,
    limit: int = Query(default=50, le=100),
    skip: int = Query(default=0, ge=0),
    db = Depends(get_db)
):
    """Get list of restaurants with filters"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Construire la requête SQL
            where_clauses = []
            params = []
            
            if category:
                where_clauses.append("JSON_CONTAINS(categories, %s)")
                params.append(json.dumps(category))
            
            if is_open is not None:
                where_clauses.append("is_open = %s")
                params.append(is_open)
            
            if min_rating:
                where_clauses.append("rating >= %s")
                params.append(min_rating)
            
            if search:
                where_clauses.append("(name LIKE %s OR description LIKE %s)")
                search_pattern = f"%{search}%"
                params.extend([search_pattern, search_pattern])
            
            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
            
            query = f"""
                SELECT id, owner_id, name, description, address, phone, email, image,
                       categories, is_open, rating, total_reviews, delivery_fee, min_order,
                       delivery_time, opening_hours, created_at, updated_at
                FROM restaurants
                WHERE {where_sql}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """
            params.extend([limit, skip])
            
            await cursor.execute(query, tuple(params))
            rows = await cursor.fetchall()
            
            restaurants = []
            for row in rows:
                restaurant = {
                    "id": row[0],
                    "owner_id": row[1],
                    "name": row[2],
                    "description": row[3],
                    "address": row[4],
                    "phone": row[5],
                    "email": row[6],
                    "image": row[7],
                    "categories": json.loads(row[8]) if row[8] else [],
                    "is_open": row[9],
                    "rating": float(row[10]) if row[10] else 0.0,
                    "total_reviews": row[11],
                    "delivery_fee": float(row[12]) if row[12] else 0.0,
                    "min_order": float(row[13]) if row[13] else 0.0,
                    "delivery_time": row[14],
                    "opening_hours": json.loads(row[15]) if row[15] else {},
                    "created_at": row[16],
                    "updated_at": row[17]
                }
                restaurants.append(restaurant)
            
            return restaurants

@router.get("/{restaurant_id}", response_model=RestaurantResponse)
async def get_restaurant(restaurant_id: str, db = Depends(get_db)):
    """Get a specific restaurant by ID"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                SELECT id, owner_id, name, description, address, phone, email, image,
                       categories, is_open, rating, total_reviews, delivery_fee, min_order,
                       delivery_time, opening_hours, created_at, updated_at
                FROM restaurants
                WHERE id = %s
                """,
                (restaurant_id,)
            )
            row = await cursor.fetchone()
            
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Restaurant not found"
                )
            
            restaurant = {
                "id": row[0],
                "owner_id": row[1],
                "name": row[2],
                "description": row[3],
                "address": row[4],
                "phone": row[5],
                "email": row[6],
                "image": row[7],
                "categories": json.loads(row[8]) if row[8] else [],
                "is_open": row[9],
                "rating": float(row[10]) if row[10] else 0.0,
                "total_reviews": row[11],
                "delivery_fee": float(row[12]) if row[12] else 0.0,
                "min_order": float(row[13]) if row[13] else 0.0,
                "delivery_time": row[14],
                "opening_hours": json.loads(row[15]) if row[15] else {},
                "created_at": row[16],
                "updated_at": row[17]
            }
            
            return restaurant

@router.post("", response_model=RestaurantResponse, status_code=status.HTTP_201_CREATED)
async def create_restaurant(
    restaurant_data: RestaurantCreate,
    db = Depends(get_db)
):
    """Create a new restaurant (restaurateur only)"""
    # TODO: Add authentication check for restaurateur role
    # For now, we'll use a placeholder owner_id
    owner_id = "placeholder-owner-id"
    
    restaurant_id = str(uuid.uuid4())
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO restaurants
                (id, owner_id, name, description, address, phone, email, image,
                 categories, is_open, rating, total_reviews, delivery_fee, min_order,
                 delivery_time, opening_hours, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                """,
                (
                    restaurant_id,
                    owner_id,
                    restaurant_data.name,
                    restaurant_data.description,
                    restaurant_data.address,
                    restaurant_data.phone,
                    restaurant_data.email or None,
                    restaurant_data.image or None,
                    json.dumps(restaurant_data.categories) if restaurant_data.categories else None,
                    True,  # is_open
                    0.0,  # rating
                    0,  # total_reviews
                    restaurant_data.delivery_fee or 2.50,
                    restaurant_data.min_order or 10.00,
                    restaurant_data.delivery_time or "30-45 min",
                    json.dumps(restaurant_data.opening_hours) if restaurant_data.opening_hours else None
                )
            )
            await conn.commit()
            
            # Récupérer le restaurant créé
            await cursor.execute(
                """
                SELECT id, owner_id, name, description, address, phone, email, image,
                       categories, is_open, rating, total_reviews, delivery_fee, min_order,
                       delivery_time, opening_hours, created_at, updated_at
                FROM restaurants
                WHERE id = %s
                """,
                (restaurant_id,)
            )
            row = await cursor.fetchone()
            
            restaurant = {
                "id": row[0],
                "owner_id": row[1],
                "name": row[2],
                "description": row[3],
                "address": row[4],
                "phone": row[5],
                "email": row[6],
                "image": row[7],
                "categories": json.loads(row[8]) if row[8] else [],
                "is_open": row[9],
                "rating": float(row[10]) if row[10] else 0.0,
                "total_reviews": row[11],
                "delivery_fee": float(row[12]) if row[12] else 0.0,
                "min_order": float(row[13]) if row[13] else 0.0,
                "delivery_time": row[14],
                "opening_hours": json.loads(row[15]) if row[15] else {},
                "created_at": row[16],
                "updated_at": row[17]
            }
            
            return restaurant

@router.put("/{restaurant_id}", response_model=RestaurantResponse)
async def update_restaurant(
    restaurant_id: str,
    restaurant_data: RestaurantCreate,
    db = Depends(get_db)
):
    """Update a restaurant (owner only)"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Check if restaurant exists
            await cursor.execute(
                "SELECT id FROM restaurants WHERE id = %s",
                (restaurant_id,)
            )
            existing = await cursor.fetchone()
            
            if not existing:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Restaurant not found"
                )
            
            # TODO: Check if current user is the owner
            
            # Update restaurant
            await cursor.execute(
                """
                UPDATE restaurants
                SET name = %s, description = %s, address = %s, phone = %s,
                    email = %s, image = %s, categories = %s, delivery_fee = %s,
                    min_order = %s, delivery_time = %s, opening_hours = %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (
                    restaurant_data.name,
                    restaurant_data.description,
                    restaurant_data.address,
                    restaurant_data.phone,
                    restaurant_data.email or None,
                    restaurant_data.image or None,
                    json.dumps(restaurant_data.categories) if restaurant_data.categories else None,
                    restaurant_data.delivery_fee or 2.50,
                    restaurant_data.min_order or 10.00,
                    restaurant_data.delivery_time or "30-45 min",
                    json.dumps(restaurant_data.opening_hours) if restaurant_data.opening_hours else None,
                    restaurant_id
                )
            )
            await conn.commit()
            
            # Get updated restaurant
            await cursor.execute(
                """
                SELECT id, owner_id, name, description, address, phone, email, image,
                       categories, is_open, rating, total_reviews, delivery_fee, min_order,
                       delivery_time, opening_hours, created_at, updated_at
                FROM restaurants
                WHERE id = %s
                """,
                (restaurant_id,)
            )
            row = await cursor.fetchone()
            
            restaurant = {
                "id": row[0],
                "owner_id": row[1],
                "name": row[2],
                "description": row[3],
                "address": row[4],
                "phone": row[5],
                "email": row[6],
                "image": row[7],
                "categories": json.loads(row[8]) if row[8] else [],
                "is_open": row[9],
                "rating": float(row[10]) if row[10] else 0.0,
                "total_reviews": row[11],
                "delivery_fee": float(row[12]) if row[12] else 0.0,
                "min_order": float(row[13]) if row[13] else 0.0,
                "delivery_time": row[14],
                "opening_hours": json.loads(row[15]) if row[15] else {},
                "created_at": row[16],
                "updated_at": row[17]
            }
            
            return restaurant

@router.delete("/{restaurant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_restaurant(restaurant_id: str, db = Depends(get_db)):
    """Delete a restaurant (owner only)"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "DELETE FROM restaurants WHERE id = %s",
                (restaurant_id,)
            )
            await conn.commit()
            
            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Restaurant not found"
                )
            
            return None

@router.patch("/{restaurant_id}/toggle-open", response_model=RestaurantResponse)
async def toggle_restaurant_open(
    restaurant_id: str,
    db = Depends(get_db)
):
    """Toggle restaurant open/closed status"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Get current status
            await cursor.execute(
                "SELECT is_open FROM restaurants WHERE id = %s",
                (restaurant_id,)
            )
            row = await cursor.fetchone()
            
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Restaurant not found"
                )
            
            new_status = not row[0]
            
            # Update status
            await cursor.execute(
                "UPDATE restaurants SET is_open = %s, updated_at = NOW() WHERE id = %s",
                (new_status, restaurant_id)
            )
            await conn.commit()
            
            # Get updated restaurant
            await cursor.execute(
                """
                SELECT id, owner_id, name, description, address, phone, email, image,
                       categories, is_open, rating, total_reviews, delivery_fee, min_order,
                       delivery_time, opening_hours, created_at, updated_at
                FROM restaurants
                WHERE id = %s
                """,
                (restaurant_id,)
            )
            row = await cursor.fetchone()
            
            restaurant = {
                "id": row[0],
                "owner_id": row[1],
                "name": row[2],
                "description": row[3],
                "address": row[4],
                "phone": row[5],
                "email": row[6],
                "image": row[7],
                "categories": json.loads(row[8]) if row[8] else [],
                "is_open": row[9],
                "rating": float(row[10]) if row[10] else 0.0,
                "total_reviews": row[11],
                "delivery_fee": float(row[12]) if row[12] else 0.0,
                "min_order": float(row[13]) if row[13] else 0.0,
                "delivery_time": row[14],
                "opening_hours": json.loads(row[15]) if row[15] else {},
                "created_at": row[16],
                "updated_at": row[17]
            }
            
            return restaurant
