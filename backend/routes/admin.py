from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import List, Optional
import aiomysql
from datetime import datetime, timezone, timedelta
import os
from services.auth_service import AuthService
from services.email_service import email_service

router = APIRouter(prefix="/admin", tags=["Administration"])

# Helper to get database pool
async def get_db():
    from server import db
    return db

# Dependency to verify admin role
async def verify_admin(authorization: str = Header(None)):
    """Verify that the user is an admin"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    token = authorization.split(" ")[1]
    payload = AuthService.decode_token(token)
    
    if not payload or payload.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return payload

@router.get("/stats")
async def get_admin_stats(
    db=Depends(get_db),
    admin: dict = Depends(verify_admin)
):
    """Get admin dashboard statistics"""
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Total users count
            await cursor.execute("SELECT COUNT(*) FROM utilisateurs")
            total_users = (await cursor.fetchone())[0]
            
            # Users by role
            await cursor.execute("""
                SELECT role, COUNT(*) 
                FROM utilisateurs 
                GROUP BY role
            """)
            users_by_role = {row[0]: row[1] for row in await cursor.fetchall()}
            
            # Pending approvals (restaurateurs and livreurs with pending status)
            await cursor.execute("""
                SELECT COUNT(*) 
                FROM utilisateurs 
                WHERE status = 'pending' 
                AND role IN ('restaurateur', 'livreur')
            """)
            pending_approvals = (await cursor.fetchone())[0]
            
            # Total restaurants
            await cursor.execute("SELECT COUNT(*) FROM restaurants")
            total_restaurants = (await cursor.fetchone())[0]
            
            # Total orders
            await cursor.execute("SELECT COUNT(*) FROM commandes")
            total_orders = (await cursor.fetchone())[0]
            
            # Recent orders (last 7 days)
            await cursor.execute("""
                SELECT COUNT(*) 
                FROM commandes 
                WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            """)
            recent_orders = (await cursor.fetchone())[0]
            
            # Revenue stats
            await cursor.execute("""
                SELECT 
                    COUNT(*) as total_orders,
                    COALESCE(SUM(total), 0) as total_revenue,
                    COALESCE(AVG(total), 0) as avg_order_value
                FROM commandes 
                WHERE payment_status = 'paid'
                AND created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            """)
            revenue_data = await cursor.fetchone()
            
            return {
                "totalUsers": total_users,
                "usersByRole": users_by_role,
                "pendingValidations": pending_approvals,
                "totalRestaurants": total_restaurants,
                "totalOrders": total_orders,
                "recentOrders": recent_orders,
                "revenue": {
                    "total": float(revenue_data[1]) if revenue_data else 0,
                    "averageOrderValue": float(revenue_data[2]) if revenue_data else 0,
                    "orderCount": revenue_data[0] if revenue_data else 0
                }
            }

@router.get("/users")
async def get_all_users(
    role: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    db=Depends(get_db),
    admin: dict = Depends(verify_admin)
):
    """Get all users with filtering and pagination"""
    offset = (page - 1) * limit
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Build WHERE clause
            where_conditions = []
            params = []
            
            if role:
                where_conditions.append("role = %s")
                params.append(role)
            
            if status:
                where_conditions.append("status = %s")
                params.append(status)
            
            where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
            
            # Get users
            await cursor.execute(f"""
                SELECT 
                    id, email, name, phone, role, status, is_active, is_verified,
                    address, profile_image, created_at, updated_at
                FROM utilisateurs 
                WHERE {where_clause}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """, params + [limit, offset])
            
            users = await cursor.fetchall()
            
            # Get total count
            await cursor.execute(f"""
                SELECT COUNT(*) 
                FROM utilisateurs 
                WHERE {where_clause}
            """, params)
            
            total = (await cursor.fetchone())[0]
            
            # Convert to list of dicts
            users_list = []
            for user in users:
                users_list.append({
                    "id": user[0],
                    "email": user[1],
                    "name": user[2],
                    "phone": user[3],
                    "role": user[4],
                    "status": user[5],
                    "is_active": user[6],
                    "is_verified": user[7],
                    "address": user[8],
                    "profile_image": user[9],
                    "created_at": user[10],
                    "updated_at": user[11]
                })
            
            return {
                "users": users_list,
                "pagination": {
                    "page": page,
                    "limit": limit,
                    "total": total,
                    "pages": (total + limit - 1) // limit
                }
            }

@router.get("/users/pending")
async def get_pending_users(
    db=Depends(get_db),
    admin: dict = Depends(verify_admin)
):
    """Get users pending approval (restaurateurs and livreurs)"""
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute("""
                SELECT 
                    id, email, name, phone, role, status, is_active, is_verified,
                    address, profile_image, created_at, updated_at
                FROM utilisateurs 
                WHERE status = 'pending' 
                AND role IN ('restaurateur', 'livreur')
                ORDER BY created_at DESC
            """)
            
            users = await cursor.fetchall()
            
            users_list = []
            for user in users:
                users_list.append({
                    "id": user[0],
                    "email": user[1],
                    "name": user[2],
                    "phone": user[3],
                    "role": user[4],
                    "status": user[5],
                    "is_active": user[6],
                    "is_verified": user[7],
                    "address": user[8],
                    "profile_image": user[9],
                    "created_at": user[10],
                    "updated_at": user[11]
                })
            
            return users_list

@router.patch("/users/{user_id}/verify")
async def verify_user(
    user_id: str,
    db=Depends(get_db),
    admin: dict = Depends(verify_admin)
):
    """Verify user account and send approval email with 48h deadline"""
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Check if user exists
            await cursor.execute(
                "SELECT id, email, name, role FROM utilisateurs WHERE id = %s",
                (user_id,)
            )
            user = await cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Calculate approval deadline (48 hours from now)
            deadline_hours = int(os.getenv("UPLOAD_DEADLINE_HOURS", "48"))
            approval_deadline = datetime.now(timezone.utc) + timedelta(hours=deadline_hours)
            
            # Update user verification status
            await cursor.execute("""
                UPDATE utilisateurs 
                SET is_verified = TRUE, status = 'active', approval_deadline = %s, updated_at = NOW()
                WHERE id = %s
            """, (approval_deadline, user_id))
            
            await conn.commit()
            
            # Send approval email with document upload link
            backend_url = os.getenv("REACT_APP_BACKEND_URL", "http://localhost:3000")
            upload_link = f"{backend_url}/upload-documents?user_id={user_id}"
            
            role_label = "restaurateur" if user[3] == "restaurateur" else "livreur"
            
            try:
                subject = "🎉 Votre inscription a été approuvée - Délices Afro-Caraïbe"
                
                body_html = f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9;">
                        <div style="background-color: #ea580c; padding: 20px; text-align: center;">
                            <h1 style="color: white; margin: 0;">🍲 Délices Afro-Caraïbe</h1>
                        </div>
                        
                        <div style="background-color: white; padding: 30px; margin-top: 20px; border-radius: 5px;">
                            <h2 style="color: #ea580c;">Félicitations {user[2]} !</h2>
                            
                            <p>Nous avons le plaisir de vous informer que votre demande d'inscription en tant que <strong>{role_label}</strong> a été approuvée !</p>
                            
                            <div style="background-color: #fff7ed; padding: 15px; border-left: 4px solid #ea580c; margin: 20px 0;">
                                <h3 style="color: #ea580c; margin-top: 0;">📋 Prochaines étapes</h3>
                                <p>Pour finaliser votre inscription, veuillez télécharger les documents requis :</p>
                                <ul>
                                    {"<li>📋 Licence restaurant / Permis d'exploitation</li><li>🆔 Carte d'identité recto-verso</li><li>🏢 Registre du commerce (KBIS)</li><li>📸 Photos du restaurant (min. 3)</li>" if user[3] == "restaurateur" else "<li>🚗 Permis de conduire</li><li>🆔 Carte d'identité</li><li>🛡️ Assurance responsabilité civile</li><li>📸 Photo du véhicule</li><li>🤳 Selfie avec pièce d'identité</li>"}
                                </ul>
                            </div>
                            
                            <div style="text-align: center; margin: 30px 0;">
                                <a href="{upload_link}" style="background-color: #ea580c; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                                    📤 Télécharger mes documents
                                </a>
                            </div>
                            
                            <div style="background-color: #fef2f2; padding: 15px; border-radius: 5px; margin-top: 20px;">
                                <p style="margin: 0; color: #dc2626;">
                                    ⏰ <strong>IMPORTANT :</strong> Veuillez compléter cette étape dans les <strong>48 heures</strong> pour activer votre compte.
                                    <br>Deadline : <strong>{approval_deadline.strftime('%d/%m/%Y à %H:%M')}</strong>
                                </p>
                            </div>
                            
                            <p style="margin-top: 30px;">
                                Si vous avez des questions, n'hésitez pas à nous contacter.
                            </p>
                            
                            <p style="color: #666; font-size: 14px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee;">
                                Cordialement,<br>
                                L'équipe Délices Afro-Caraïbe
                            </p>
                        </div>
                    </div>
                </body>
                </html>
                """
                
                email_service.send_email(user[1], subject, body_html)
                email_sent = True
            except Exception as e:
                print(f"Failed to send approval email: {e}")
                email_sent = False
            
            return {
                "message": "User verified successfully",
                "email_sent": email_sent,
                "deadline": approval_deadline.isoformat()
            }

@router.patch("/users/{user_id}/activate")
async def activate_user_after_documents(
    user_id: str,
    db=Depends(get_db),
    admin: dict = Depends(verify_admin)
):
    """Activate user account after document verification"""
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Check if user exists
            await cursor.execute(
                "SELECT id, email, name, role FROM utilisateurs WHERE id = %s",
                (user_id,)
            )
            user = await cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Update to ACTIVE status
            await cursor.execute("""
                UPDATE utilisateurs 
                SET status = 'active', is_active = TRUE, is_verified = TRUE, updated_at = NOW()
                WHERE id = %s
            """, (user_id,))
            
            await conn.commit()
            
            # Send welcome email
            try:
                subject = "✅ Votre compte est maintenant actif - Délices Afro-Caraïbe"
                role_label = "restaurateur" if user[3] == "restaurateur" else "livreur"
                
                body_html = f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9;">
                        <div style="background-color: #10b981; padding: 20px; text-align: center;">
                            <h1 style="color: white; margin: 0;">🎉 Compte Activé !</h1>
                        </div>
                        
                        <div style="background-color: white; padding: 30px; margin-top: 20px; border-radius: 5px;">
                            <h2 style="color: #10b981;">Bienvenue {user[2]} !</h2>
                            
                            <p>Votre compte <strong>{role_label}</strong> est maintenant <strong>pleinement opérationnel</strong> sur Délices Afro-Caraïbe !</p>
                            
                            <div style="background-color: #d1fae5; padding: 15px; border-left: 4px solid #10b981; margin: 20px 0;">
                                <h3 style="color: #10b981; margin-top: 0;">✅ Prochaines étapes</h3>
                                <p>Vous pouvez maintenant :</p>
                                <ul>
                                    {"<li>📋 Gérer votre menu et vos plats</li><li>📦 Recevoir et gérer les commandes</li><li>📊 Consulter vos statistiques</li><li>⚙️ Configurer votre profil restaurant</li>" if user[3] == "restaurateur" else "<li>🚴 Accepter des livraisons</li><li>📍 Gérer votre zone de livraison</li><li>💰 Consulter vos gains</li><li>📊 Voir votre historique</li>"}
                                </ul>
                            </div>
                            
                            <div style="text-align: center; margin: 30px 0;">
                                <a href="{os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:3000')}/login" style="background-color: #10b981; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                                    🚀 Accéder à mon compte
                                </a>
                            </div>
                            
                            <p style="margin-top: 30px;">
                                Si vous avez des questions, notre équipe est là pour vous aider.
                            </p>
                            
                            <p style="color: #666; font-size: 14px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee;">
                                Cordialement,<br>
                                L'équipe Délices Afro-Caraïbe
                            </p>
                        </div>
                    </div>
                </body>
                </html>
                """
                
                email_service.send_email(user[1], subject, body_html)
                email_sent = True
            except Exception as e:
                print(f"Failed to send activation email: {e}")
                email_sent = False
            
            return {
                "message": "User activated successfully", 
                "email_sent": email_sent
            }

@router.patch("/users/{user_id}/reject")
async def reject_user(
    user_id: str,
    rejection_data: dict,
    db=Depends(get_db),
    admin: dict = Depends(verify_admin)
):
    """Reject user account and send rejection email with reason"""
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Check if user exists
            await cursor.execute(
                "SELECT id, email, name, role FROM utilisateurs WHERE id = %s",
                (user_id,)
            )
            user = await cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            reason = rejection_data.get("reason", "Informations incomplètes ou ne répondant pas aux critères requis.")
            
            # Update user status to rejected
            await cursor.execute("""
                UPDATE utilisateurs 
                SET is_active = FALSE, is_verified = FALSE, status = 'rejected', 
                    rejection_reason = %s, updated_at = NOW()
                WHERE id = %s
            """, (reason, user_id))
            
            await conn.commit()
            
            # Send rejection email
            role_label = "restaurateur" if user[3] == "restaurateur" else "livreur"
            
            try:
                email_service.send_rejection_email(
                    user_email=user[1],
                    user_name=user[2],
                    user_role=role_label,
                    reason=reason
                )
                email_sent = True
            except Exception as e:
                print(f"Failed to send rejection email: {e}")
                email_sent = False
            
            return {
                "message": "User rejected successfully", 
                "email_sent": email_sent
            }

@router.patch("/users/{user_id}/status")
async def update_user_status(
    user_id: str,
    status_data: dict,
    db=Depends(get_db),
    admin: dict = Depends(verify_admin)
):
    """Update user active status"""
    is_active = status_data.get("is_active")
    
    if not isinstance(is_active, bool):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="is_active must be a boolean"
        )
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Check if user exists
            await cursor.execute(
                "SELECT id FROM utilisateurs WHERE id = %s",
                (user_id,)
            )
            user = await cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Update user status
            await cursor.execute("""
                UPDATE utilisateurs 
                SET is_active = %s, updated_at = NOW()
                WHERE id = %s
            """, (is_active, user_id))
            
            await conn.commit()
            
            return {
                "message": "User status updated successfully", 
                "is_active": is_active
            }

@router.get("/restaurants")
async def get_all_restaurants(
    page: int = 1,
    limit: int = 20,
    is_open: Optional[bool] = None,
    db=Depends(get_db),
    admin: dict = Depends(verify_admin)
):
    """Get all restaurants with pagination"""
    offset = (page - 1) * limit
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Build WHERE clause
            where_conditions = []
            params = []
            
            if is_open is not None:
                where_conditions.append("is_open = %s")
                params.append(is_open)
            
            where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
            
            # Get restaurants
            await cursor.execute(f"""
                SELECT 
                    r.*,
                    u.name as owner_name,
                    u.email as owner_email
                FROM restaurants r
                LEFT JOIN utilisateurs u ON r.owner_id = u.id
                WHERE {where_clause}
                ORDER BY r.created_at DESC
                LIMIT %s OFFSET %s
            """, params + [limit, offset])
            
            restaurants = await cursor.fetchall()
            
            # Get total count
            await cursor.execute(f"""
                SELECT COUNT(*) 
                FROM restaurants 
                WHERE {where_clause}
            """, params)
            
            total = (await cursor.fetchone())[0]
            
            # Convert to list of dicts
            restaurants_list = []
            for resto in restaurants:
                restaurants_list.append({
                    "id": resto[0],
                    "owner_id": resto[1],
                    "name": resto[2],
                    "description": resto[3],
                    "address": resto[4],
                    "phone": resto[5],
                    "email": resto[6],
                    "image": resto[7],
                    "categories": resto[8],
                    "is_open": resto[9],
                    "rating": float(resto[10]) if resto[10] else 0,
                    "total_reviews": resto[11],
                    "delivery_fee": float(resto[12]) if resto[12] else 0,
                    "min_order": float(resto[13]) if resto[13] else 0,
                    "delivery_time": resto[14],
                    "opening_hours": resto[15],
                    "created_at": resto[16],
                    "updated_at": resto[17],
                    "owner_name": resto[18],
                    "owner_email": resto[19]
                })
            
            return {
                "restaurants": restaurants_list,
                "pagination": {
                    "page": page,
                    "limit": limit,
                    "total": total,
                    "pages": (total + limit - 1) // limit
                }
            }