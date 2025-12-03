from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, desc
from datetime import datetime, timedelta, timezone
from typing import Dict

from db.database import get_db
from models.restaurant import Restaurant
from models.commande import Commande, CommandeStatus
from models.livraison import Livraison, LivraisonStatus
from models.plat import Plat
from models.user import User

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/restaurant/{restaurant_id}")
async def get_restaurant_analytics(
    restaurant_id: str,
    days: int = 30,
    db: AsyncSession = Depends(get_db)
):
    """Get analytics for a restaurant"""
    # Verify restaurant exists
    restaurant = await db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    # Calculate date range
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=days)
    
    # Get orders in date range
    orders_query = select(Commande).where(
        and_(
            Commande.restaurant_id == restaurant_id,
            Commande.created_at >= start_date,
            Commande.created_at <= end_date
        )
    )
    
    result = await db.execute(orders_query)
    orders = result.scalars().all()
    
    # Calculate statistics
    total_orders = len(orders)
    total_revenue = sum(order.total_price for order in orders)
    
    # Orders by status
    orders_by_status = {}
    for status in CommandeStatus:
        count_query = select(func.count(Commande.id)).where(
            and_(
                Commande.restaurant_id == restaurant_id,
                Commande.status == status,
                Commande.created_at >= start_date,
                Commande.created_at <= end_date
            )
        )
        count = await db.scalar(count_query)
        orders_by_status[status.value] = count
    
    # Average order value
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    
    # Get most popular dishes
    popular_dishes_query = """
    SELECT 
        p.id,
        p.name,
        SUM(ci.quantity) as total_quantity,
        SUM(ci.subtotal) as total_revenue
    FROM commande_items ci
    JOIN plats p ON ci.plat_id = p.id
    JOIN commandes c ON ci.commande_id = c.id
    WHERE c.restaurant_id = :restaurant_id 
    AND c.created_at >= :start_date 
    AND c.created_at <= :end_date
    GROUP BY p.id, p.name
    ORDER BY total_quantity DESC
    LIMIT 10
    """
    
    result = await db.execute(
        popular_dishes_query,
        {"restaurant_id": restaurant_id, "start_date": start_date, "end_date": end_date}
    )
    popular_dishes = [
        {
            "id": row[0],
            "name": row[1],
            "count": row[2],
            "revenue": float(row[3])
        }
        for row in result.fetchall()
    ]
    
    # Orders by day (for chart)
    orders_by_day_query = """
    SELECT 
        DATE(created_at) as order_date,
        COUNT(*) as order_count,
        SUM(total_price) as daily_revenue
    FROM commandes 
    WHERE restaurant_id = :restaurant_id 
    AND created_at >= :start_date 
    AND created_at <= :end_date
    GROUP BY DATE(created_at)
    ORDER BY order_date
    """
    
    result = await db.execute(
        orders_by_day_query,
        {"restaurant_id": restaurant_id, "start_date": start_date, "end_date": end_date}
    )
    
    orders_timeline = [
        {
            "date": row[0].isoformat(),
            "count": row[1],
            "revenue": float(row[2])
        }
        for row in result.fetchall()
    ]
    
    return {
        "restaurant_id": restaurant_id,
        "restaurant_name": restaurant.name,
        "period_days": days,
        "summary": {
            "total_orders": total_orders,
            "total_revenue": round(total_revenue, 2),
            "avg_order_value": round(avg_order_value, 2),
            "orders_by_status": orders_by_status
        },
        "popular_dishes": popular_dishes,
        "orders_timeline": orders_timeline
    }

@router.get("/livreur/{livreur_id}")
async def get_livreur_analytics(
    livreur_id: str,
    days: int = 30,
    db: AsyncSession = Depends(get_db)
):
    """Get analytics for a delivery person"""
    # Verify livreur exists
    livreur = await db.get(User, livreur_id)
    if not livreur or livreur.role != "livreur":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Livreur not found"
        )
    
    # Calculate date range
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=days)
    
    # Get deliveries in date range
    livraisons_query = select(Livraison).where(
        and_(
            Livraison.livreur_id == livreur_id,
            Livraison.created_at >= start_date,
            Livraison.created_at <= end_date
        )
    )
    
    result = await db.execute(livraisons_query)
    livraisons = result.scalars().all()
    
    # Calculate statistics
    total_deliveries = len(livraisons)
    completed_deliveries = len([l for l in livraisons if l.status == LivraisonStatus.LIVREE])
    
    # Deliveries by status
    deliveries_by_status = {}
    for status in LivraisonStatus:
        count_query = select(func.count(Livraison.id)).where(
            and_(
                Livraison.livreur_id == livreur_id,
                Livraison.status == status,
                Livraison.created_at >= start_date,
                Livraison.created_at <= end_date
            )
        )
        count = await db.scalar(count_query)
        deliveries_by_status[status.value] = count
    
    # Calculate total distance
    total_distance = sum(l.distance_km for l in livraisons if l.distance_km)
    
    # Average delivery time (only for completed)
    delivery_times = []
    for livraison in livraisons:
        if livraison.pickup_time and livraison.delivery_time:
            duration_minutes = (livraison.delivery_time - livraison.pickup_time).total_seconds() / 60
            delivery_times.append(duration_minutes)
    
    avg_delivery_time = sum(delivery_times) / len(delivery_times) if delivery_times else 0
    
    return {
        "livreur_id": livreur_id,
        "livreur_name": livreur.name,
        "period_days": days,
        "summary": {
            "total_deliveries": total_deliveries,
            "completed_deliveries": completed_deliveries,
            "total_distance_km": round(total_distance, 2),
            "avg_delivery_time_minutes": round(avg_delivery_time, 2),
            "deliveries_by_status": deliveries_by_status
        }
    }