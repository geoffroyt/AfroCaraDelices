"""
Cron job to check document upload deadlines
Run this daily to check for expired approval deadlines
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from datetime import datetime, timezone
from services.email_service import email_service

async def check_expired_deadlines():
    """Check for users who have passed their 48h deadline without uploading documents"""
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017/')
    db_name = os.environ.get('DB_NAME', 'delices_db')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    now = datetime.now(timezone.utc)
    
    # Find users with status "approuvé" who have passed their deadline
    expired_users = await db.users.find({
        "status": "approuvé",
        "approval_deadline": {"$exists": True, "$ne": None}
    }, {"_id": 0}).to_list(1000)
    
    expired_count = 0
    
    for user in expired_users:
        deadline_str = user.get("approval_deadline")
        if not deadline_str:
            continue
        
        try:
            deadline = datetime.fromisoformat(deadline_str)
            
            # Check if deadline has passed
            if now > deadline:
                # Update status to rejected/expired
                await db.users.update_one(
                    {"id": user["id"]},
                    {"$set": {
                        "status": "rejeté",
                        "is_active": False,
                        "rejection_reason": "Délai de 48h dépassé pour l'upload des documents",
                        "updated_at": now.isoformat()
                    }}
                )
                
                # Send notification email
                try:
                    role_label = "restaurateur" if user["role"] == "restaurateur" else "livreur"
                    email_service.send_rejection_email(
                        user_email=user["email"],
                        user_name=user["name"],
                        user_role=role_label,
                        reason="Le délai de 48 heures pour télécharger vos documents est dépassé. Veuillez soumettre une nouvelle demande d'inscription."
                    )
                except Exception as e:
                    print(f"Failed to send expiration email to {user['email']}: {e}")
                
                # Notify admin
                try:
                    admin_email = os.getenv("ADMIN_EMAIL", "admin@delices.com")
                    subject = f"⏰ Inscription expirée - {user['name']}"
                    body_html = f"""
                    <html>
                    <body style="font-family: Arial, sans-serif;">
                        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                            <h2 style="color: #dc2626;">⏰ Inscription Expirée</h2>
                            <p><strong>Utilisateur:</strong> {user['name']} ({user['email']})</p>
                            <p><strong>Type:</strong> {user['role']}</p>
                            <p><strong>Deadline dépassée:</strong> {deadline.strftime('%d/%m/%Y %H:%M')}</p>
                            <p>L'utilisateur n'a pas uploadé ses documents dans les 48h. Son compte a été marqué comme rejeté.</p>
                        </div>
                    </body>
                    </html>
                    """
                    email_service.send_email(admin_email, subject, body_html)
                except Exception as e:
                    print(f"Failed to send admin notification: {e}")
                
                expired_count += 1
                print(f"✅ Expired: {user['name']} ({user['email']}) - Deadline: {deadline_str}")
        
        except Exception as e:
            print(f"Error processing user {user.get('email')}: {e}")
    
    print(f"\n📊 Total expired accounts processed: {expired_count}")
    return expired_count

if __name__ == "__main__":
    asyncio.run(check_expired_deadlines())
