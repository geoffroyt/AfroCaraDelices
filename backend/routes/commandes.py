from fastapi import APIRouter, HTTPException, status, Depends, Query
from models.commande import Commande, CommandeCreate, CommandeResponse, CommandeStatus
from typing import List, Optional
from datetime import datetime, timezone, timedelta
import uuid
import json

router = APIRouter(prefix="/commandes", tags=["Commandes"])

async def get_db():
    from server import db
    return db

@router.get("", response_model=List[CommandeResponse])
async def get_commandes(
    client_id: Optional[str] = None,
    restaurant_id: Optional[str] = None,
    livreur_id: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = Query(default=50, le=100),
    skip: int = Query(default=0, ge=0),
    db = Depends(get_db)
):
    """Get list of orders with filters"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            where_clauses = []
            params = []
            
            if client_id:
                where_clauses.append("client_id = %s")
                params.append(client_id)
            
            if restaurant_id:
                where_clauses.append("restaurant_id = %s")
                params.append(restaurant_id)
            
            if livreur_id:
                where_clauses.append("livreur_id = %s")
                params.append(livreur_id)
            
            if status:
                where_clauses.append("status = %s")
                params.append(status)
            
            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
            
            query = f"""
                SELECT id, client_id, restaurant_id, livreur_id, status, items,
                       subtotal, delivery_fee, tax, total, delivery_address,
                       delivery_instructions, payment_method, payment_status,
                       payment_intent_id, estimated_delivery_time, delivered_at,
                       cancelled_at, cancellation_reason, rating, review,
                       created_at, updated_at
                FROM commandes
                WHERE {where_sql}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """
            params.extend([limit, skip])
            
            await cursor.execute(query, tuple(params))
            rows = await cursor.fetchall()
            
            commandes = []
            for row in rows:
                commande = {
                    "id": row[0],
                    "client_id": row[1],
                    "restaurant_id": row[2],
                    "livreur_id": row[3],
                    "status": row[4],
                    "items": json.loads(row[5]) if row[5] else [],
                    "subtotal": float(row[6]) if row[6] else 0.0,
                    "delivery_fee": float(row[7]) if row[7] else 0.0,
                    "tax": float(row[8]) if row[8] else 0.0,
                    "total": float(row[9]) if row[9] else 0.0,
                    "delivery_address": row[10],
                    "delivery_instructions": row[11],
                    "payment_method": row[12],
                    "payment_status": row[13],
                    "payment_intent_id": row[14],
                    "estimated_delivery_time": row[15],
                    "delivered_at": row[16],
                    "cancelled_at": row[17],
                    "cancellation_reason": row[18],
                    "rating": row[19],
                    "review": row[20],
                    "created_at": row[21],
                    "updated_at": row[22]
                }
                commandes.append(commande)
            
            return commandes

@router.get("/{commande_id}", response_model=CommandeResponse)
async def get_commande(commande_id: str, db = Depends(get_db)):
    """Get a specific order by ID"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                SELECT id, client_id, restaurant_id, livreur_id, status, items,
                       subtotal, delivery_fee, tax, total, delivery_address,
                       delivery_instructions, payment_method, payment_status,
                       payment_intent_id, estimated_delivery_time, delivered_at,
                       cancelled_at, cancellation_reason, rating, review,
                       created_at, updated_at
                FROM commandes
                WHERE id = %s
                """,
                (commande_id,)
            )
            row = await cursor.fetchone()
            
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Commande not found"
                )
            
            commande = {
                "id": row[0],
                "client_id": row[1],
                "restaurant_id": row[2],
                "livreur_id": row[3],
                "status": row[4],
                "items": json.loads(row[5]) if row[5] else [],
                "subtotal": float(row[6]) if row[6] else 0.0,
                "delivery_fee": float(row[7]) if row[7] else 0.0,
                "tax": float(row[8]) if row[8] else 0.0,
                "total": float(row[9]) if row[9] else 0.0,
                "delivery_address": row[10],
                "delivery_instructions": row[11],
                "payment_method": row[12],
                "payment_status": row[13],
                "payment_intent_id": row[14],
                "estimated_delivery_time": row[15],
                "delivered_at": row[16],
                "cancelled_at": row[17],
                "cancellation_reason": row[18],
                "rating": row[19],
                "review": row[20],
                "created_at": row[21],
                "updated_at": row[22]
            }
            
            return commande

@router.post("", response_model=CommandeResponse, status_code=status.HTTP_201_CREATED)
async def create_commande(
    commande_data: CommandeCreate,
    db = Depends(get_db)
):
    """Create a new order"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Verify restaurant exists
            await cursor.execute(
                "SELECT id, delivery_fee FROM restaurants WHERE id = %s",
                (commande_data.restaurant_id,)
            )
            restaurant = await cursor.fetchone()
            
            if not restaurant:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Restaurant not found"
                )
            
            # TODO: Get client_id from authenticated user
            # Pour l'instant, utiliser le premier client de la base
            await cursor.execute("SELECT id FROM utilisateurs WHERE role='client' LIMIT 1")
            client_row = await cursor.fetchone()
            client_id = client_row[0] if client_row else "placeholder-client-id"
            
            # Calculate totals
            subtotal = sum(item.price * item.quantity for item in commande_data.items)
            delivery_fee = float(restaurant[1]) if restaurant[1] else 2.50
            tax = subtotal * 0.1  # 10% tax
            total = subtotal + delivery_fee + tax
            
            commande_id = str(uuid.uuid4())
            
            # Estimate delivery time (45 minutes from now)
            estimated_delivery_time = datetime.now(timezone.utc) + timedelta(minutes=45)
            
            await cursor.execute(
                """
                INSERT INTO commandes
                (id, client_id, restaurant_id, status, items, subtotal, delivery_fee,
                 tax, total, delivery_address, delivery_instructions, payment_method,
                 payment_status, estimated_delivery_time, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                """,
                (
                    commande_id,
                    client_id,
                    commande_data.restaurant_id,
                    'pending',
                    json.dumps([item.model_dump() for item in commande_data.items]),
                    subtotal,
                    delivery_fee,
                    tax,
                    total,
                    commande_data.delivery_address,
                    commande_data.delivery_instructions or None,
                    commande_data.payment_method,
                    'pending',
                    estimated_delivery_time
                )
            )
            await conn.commit()
            
            # Récupérer la commande créée
            await cursor.execute(
                """
                SELECT id, client_id, restaurant_id, livreur_id, status, items,
                       subtotal, delivery_fee, tax, total, delivery_address,
                       delivery_instructions, payment_method, payment_status,
                       payment_intent_id, estimated_delivery_time, delivered_at,
                       cancelled_at, cancellation_reason, rating, review,
                       created_at, updated_at
                FROM commandes
                WHERE id = %s
                """,
                (commande_id,)
            )
            row = await cursor.fetchone()
            
            commande = {
                "id": row[0],
                "client_id": row[1],
                "restaurant_id": row[2],
                "livreur_id": row[3],
                "status": row[4],
                "items": json.loads(row[5]) if row[5] else [],
                "subtotal": float(row[6]) if row[6] else 0.0,
                "delivery_fee": float(row[7]) if row[7] else 0.0,
                "tax": float(row[8]) if row[8] else 0.0,
                "total": float(row[9]) if row[9] else 0.0,
                "delivery_address": row[10],
                "delivery_instructions": row[11],
                "payment_method": row[12],
                "payment_status": row[13],
                "payment_intent_id": row[14],
                "estimated_delivery_time": row[15],
                "delivered_at": row[16],
                "cancelled_at": row[17],
                "cancellation_reason": row[18],
                "rating": row[19],
                "review": row[20],
                "created_at": row[21],
                "updated_at": row[22]
            }
            
            return commande

@router.patch("/{commande_id}/status", response_model=CommandeResponse)
async def update_commande_status(
    commande_id: str,
    new_status: str,
    db = Depends(get_db)
):
    """Update order status"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Check if commande exists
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
            
            # Update status
            await cursor.execute(
                "UPDATE commandes SET status = %s, updated_at = NOW() WHERE id = %s",
                (new_status, commande_id)
            )
            await conn.commit()
            
            # Get updated commande
            await cursor.execute(
                """
                SELECT id, client_id, restaurant_id, livreur_id, status, items,
                       subtotal, delivery_fee, tax, total, delivery_address,
                       delivery_instructions, payment_method, payment_status,
                       payment_intent_id, estimated_delivery_time, delivered_at,
                       cancelled_at, cancellation_reason, rating, review,
                       created_at, updated_at
                FROM commandes
                WHERE id = %s
                """,
                (commande_id,)
            )
            row = await cursor.fetchone()
            
            commande = {
                "id": row[0],
                "client_id": row[1],
                "restaurant_id": row[2],
                "livreur_id": row[3],
                "status": row[4],
                "items": json.loads(row[5]) if row[5] else [],
                "subtotal": float(row[6]) if row[6] else 0.0,
                "delivery_fee": float(row[7]) if row[7] else 0.0,
                "tax": float(row[8]) if row[8] else 0.0,
                "total": float(row[9]) if row[9] else 0.0,
                "delivery_address": row[10],
                "delivery_instructions": row[11],
                "payment_method": row[12],
                "payment_status": row[13],
                "payment_intent_id": row[14],
                "estimated_delivery_time": row[15],
                "delivered_at": row[16],
                "cancelled_at": row[17],
                "cancellation_reason": row[18],
                "rating": row[19],
                "review": row[20],
                "created_at": row[21],
                "updated_at": row[22]
            }
            
            return commande

@router.delete("/{commande_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_commande(commande_id: str, reason: Optional[str] = None, db = Depends(get_db)):
    """Cancel an order"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                UPDATE commandes
                SET status = 'cancelled', cancelled_at = NOW(),
                    cancellation_reason = %s, updated_at = NOW()
                WHERE id = %s
                """,
                (reason, commande_id)
            )
            await conn.commit()
            
            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Commande not found"
                )
            
            return None
