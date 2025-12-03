from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Optional
from datetime import datetime, timezone
import uuid
import json

router = APIRouter(prefix="/livraisons", tags=["Livraisons"])

async def get_db():
    from server import db
    return db

@router.get("")
async def get_livraisons(
    livreur_id: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = Query(default=50, le=100),
    skip: int = Query(default=0, ge=0),
    db = Depends(get_db)
):
    """Get list of deliveries with filters"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            where_clauses = []
            params = []
            
            if livreur_id:
                where_clauses.append("livreur_id = %s")
                params.append(livreur_id)
            
            if status:
                where_clauses.append("status = %s")
                params.append(status)
            
            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
            
            query = f"""
                SELECT id, commande_id, livreur_id, status, pickup_time, delivery_time,
                       location_lat, location_lng, distance_km, notes, created_at, updated_at
                FROM livraisons
                WHERE {where_sql}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """
            params.extend([limit, skip])
            
            await cursor.execute(query, tuple(params))
            rows = await cursor.fetchall()
            
            livraisons = []
            for row in rows:
                livraison = {
                    "id": row[0],
                    "commande_id": row[1],
                    "livreur_id": row[2],
                    "status": row[3],
                    "pickup_time": row[4],
                    "delivery_time": row[5],
                    "location_lat": float(row[6]) if row[6] else None,
                    "location_lng": float(row[7]) if row[7] else None,
                    "distance_km": float(row[8]) if row[8] else None,
                    "notes": row[9],
                    "created_at": row[10],
                    "updated_at": row[11]
                }
                livraisons.append(livraison)
            
            return livraisons

@router.get("/{livraison_id}")
async def get_livraison(livraison_id: str, db = Depends(get_db)):
    """Get a specific delivery by ID"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                SELECT id, commande_id, livreur_id, status, pickup_time, delivery_time,
                       location_lat, location_lng, distance_km, notes, created_at, updated_at
                FROM livraisons
                WHERE id = %s
                """,
                (livraison_id,)
            )
            row = await cursor.fetchone()
            
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Livraison not found"
                )
            
            livraison = {
                "id": row[0],
                "commande_id": row[1],
                "livreur_id": row[2],
                "status": row[3],
                "pickup_time": row[4],
                "delivery_time": row[5],
                "location_lat": float(row[6]) if row[6] else None,
                "location_lng": float(row[7]) if row[7] else None,
                "distance_km": float(row[8]) if row[8] else None,
                "notes": row[9],
                "created_at": row[10],
                "updated_at": row[11]
            }
            
            return livraison

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_livraison(
    commande_id: str,
    livreur_id: str,
    db = Depends(get_db)
):
    """Create a new delivery"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Verify commande exists
            await cursor.execute(
                "SELECT id FROM commandes WHERE id = %s",
                (commande_id,)
            )
            commande = await cursor.fetchone()
            
            if not commande:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Commande not found"
                )
            
            # Verify livreur exists
            await cursor.execute(
                "SELECT id FROM utilisateurs WHERE id = %s AND role = 'livreur'",
                (livreur_id,)
            )
            livreur = await cursor.fetchone()
            
            if not livreur:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Livreur not found"
                )
            
            livraison_id = str(uuid.uuid4())
            
            await cursor.execute(
                """
                INSERT INTO livraisons
                (id, commande_id, livreur_id, status, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
                """,
                (livraison_id, commande_id, livreur_id, 'assigned')
            )
            await conn.commit()
            
            # Update commande with livreur_id
            await cursor.execute(
                "UPDATE commandes SET livreur_id = %s, status = 'confirmed' WHERE id = %s",
                (livreur_id, commande_id)
            )
            await conn.commit()
            
            # Get created livraison
            await cursor.execute(
                """
                SELECT id, commande_id, livreur_id, status, pickup_time, delivery_time,
                       location_lat, location_lng, distance_km, notes, created_at, updated_at
                FROM livraisons
                WHERE id = %s
                """,
                (livraison_id,)
            )
            row = await cursor.fetchone()
            
            livraison = {
                "id": row[0],
                "commande_id": row[1],
                "livreur_id": row[2],
                "status": row[3],
                "pickup_time": row[4],
                "delivery_time": row[5],
                "location_lat": float(row[6]) if row[6] else None,
                "location_lng": float(row[7]) if row[7] else None,
                "distance_km": float(row[8]) if row[8] else None,
                "notes": row[9],
                "created_at": row[10],
                "updated_at": row[11]
            }
            
            return livraison

@router.patch("/{livraison_id}/status")
async def update_livraison_status(
    livraison_id: str,
    new_status: str,
    location_lat: Optional[float] = None,
    location_lng: Optional[float] = None,
    db = Depends(get_db)
):
    """Update delivery status and location"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Check if livraison exists
            await cursor.execute(
                "SELECT id, commande_id FROM livraisons WHERE id = %s",
                (livraison_id,)
            )
            livraison = await cursor.fetchone()
            
            if not livraison:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Livraison not found"
                )
            
            # Update livraison
            update_fields = ["status = %s", "updated_at = NOW()"]
            params = [new_status]
            
            if location_lat is not None:
                update_fields.append("location_lat = %s")
                params.append(location_lat)
            
            if location_lng is not None:
                update_fields.append("location_lng = %s")
                params.append(location_lng)
            
            # Set pickup_time when picked up
            if new_status == 'picked_up':
                update_fields.append("pickup_time = NOW()")
            
            # Set delivery_time when delivered
            if new_status == 'delivered':
                update_fields.append("delivery_time = NOW()")
            
            params.append(livraison_id)
            
            query = f"UPDATE livraisons SET {', '.join(update_fields)} WHERE id = %s"
            await cursor.execute(query, tuple(params))
            await conn.commit()
            
            # Update commande status
            commande_status_map = {
                'assigned': 'confirmed',
                'picked_up': 'preparing',
                'in_transit': 'in_delivery',
                'delivered': 'delivered',
                'failed': 'cancelled'
            }
            
            if new_status in commande_status_map:
                await cursor.execute(
                    "UPDATE commandes SET status = %s WHERE id = %s",
                    (commande_status_map[new_status], livraison[1])
                )
                await conn.commit()
            
            # Get updated livraison
            await cursor.execute(
                """
                SELECT id, commande_id, livreur_id, status, pickup_time, delivery_time,
                       location_lat, location_lng, distance_km, notes, created_at, updated_at
                FROM livraisons
                WHERE id = %s
                """,
                (livraison_id,)
            )
            row = await cursor.fetchone()
            
            livraison = {
                "id": row[0],
                "commande_id": row[1],
                "livreur_id": row[2],
                "status": row[3],
                "pickup_time": row[4],
                "delivery_time": row[5],
                "location_lat": float(row[6]) if row[6] else None,
                "location_lng": float(row[7]) if row[7] else None,
                "distance_km": float(row[8]) if row[8] else None,
                "notes": row[9],
                "created_at": row[10],
                "updated_at": row[11]
            }
            
            return livraison
