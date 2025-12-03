import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.from_email = os.getenv("FROM_EMAIL", "noreply@delices.com")
        self.mock_mode = os.getenv("EMAIL_MOCK_MODE", "true").lower() == "true"
        
    def send_email(self, to_email: str, subject: str, body_html: str, body_text: Optional[str] = None):
        """
        Send email with HTML and optional text fallback
        """
        if self.mock_mode:
            logger.info(f"📧 [MOCK EMAIL] Sending to: {to_email}")
            logger.info(f"📧 [MOCK EMAIL] Subject: {subject}")
            logger.info(f"📧 [MOCK EMAIL] Body: {body_html[:200]}...")
            print(f"\n{'='*80}")
            print(f"📧 MOCK EMAIL SENT")
            print(f"{'='*80}")
            print(f"To: {to_email}")
            print(f"Subject: {subject}")
            print(f"Body:\n{body_html}")
            print(f"{'='*80}\n")
            return True
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            # Add text and HTML parts
            if body_text:
                part1 = MIMEText(body_text, 'plain')
                msg.attach(part1)
            
            part2 = MIMEText(body_html, 'html')
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.sendmail(self.from_email, to_email, msg.as_string())
            
            logger.info(f"✅ Email sent to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to send email to {to_email}: {str(e)}")
            return False
    
    def send_approval_email(self, user_email: str, user_name: str, user_role: str, upload_link: str):
        """
        Send approval email with document upload link
        """
        subject = "🎉 Votre inscription a été approuvée - Délices Afro-Caraïbe"
        
        body_html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9;">
                <div style="background-color: #ea580c; padding: 20px; text-align: center;">
                    <h1 style="color: white; margin: 0;">🍲 Délices Afro-Caraïbe</h1>
                </div>
                
                <div style="background-color: white; padding: 30px; margin-top: 20px; border-radius: 5px;">
                    <h2 style="color: #ea580c;">Félicitations {user_name} !</h2>
                    
                    <p>Nous avons le plaisir de vous informer que votre demande d'inscription en tant que <strong>{user_role}</strong> a été approuvée !</p>
                    
                    <div style="background-color: #fff7ed; padding: 15px; border-left: 4px solid #ea580c; margin: 20px 0;">
                        <h3 style="color: #ea580c; margin-top: 0;">📋 Prochaines étapes</h3>
                        <p>Pour finaliser votre inscription, veuillez télécharger les documents requis :</p>
                        <ul>
                            {"<li>📋 Licence restaurant / Permis d'exploitation</li><li>🆔 Carte d'identité recto-verso</li><li>🏢 Registre du commerce (optionnel)</li>" if user_role == "restaurateur" else "<li>🚗 Permis de conduire</li><li>🆔 Carte d'identité</li><li>🛡️ Assurance responsabilité civile</li>"}
                        </ul>
                    </div>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{upload_link}" style="background-color: #ea580c; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                            📤 Télécharger mes documents
                        </a>
                    </div>
                    
                    <div style="background-color: #fef2f2; padding: 15px; border-radius: 5px; margin-top: 20px;">
                        <p style="margin: 0; color: #dc2626;">
                            ⏰ <strong>Important :</strong> Veuillez compléter cette étape dans les <strong>7 jours</strong> pour activer votre compte.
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
        
        return self.send_email(user_email, subject, body_html)
    
    def send_rejection_email(self, user_email: str, user_name: str, user_role: str, reason: str):
        """
        Send rejection email with reason
        """
        subject = "Votre demande d'inscription - Délices Afro-Caraïbe"
        
        body_html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9;">
                <div style="background-color: #ea580c; padding: 20px; text-align: center;">
                    <h1 style="color: white; margin: 0;">🍲 Délices Afro-Caraïbe</h1>
                </div>
                
                <div style="background-color: white; padding: 30px; margin-top: 20px; border-radius: 5px;">
                    <h2 style="color: #ea580c;">Bonjour {user_name},</h2>
                    
                    <p>Nous vous remercions de votre intérêt pour rejoindre Délices Afro-Caraïbe en tant que <strong>{user_role}</strong>.</p>
                    
                    <p>Malheureusement, nous ne pouvons pas donner suite à votre demande pour le moment.</p>
                    
                    <div style="background-color: #fef2f2; padding: 15px; border-left: 4px solid #dc2626; margin: 20px 0;">
                        <h3 style="color: #dc2626; margin-top: 0;">📝 Raison du rejet</h3>
                        <p style="margin: 0;">{reason if reason else "Informations incomplètes ou ne répondant pas aux critères requis."}</p>
                    </div>
                    
                    <div style="background-color: #eff6ff; padding: 15px; border-radius: 5px; margin-top: 20px;">
                        <p style="margin: 0; color: #1e40af;">
                            💡 <strong>Vous pouvez soumettre une nouvelle demande</strong> après avoir corrigé les points mentionnés ci-dessus.
                        </p>
                    </div>
                    
                    <p style="margin-top: 30px;">
                        Si vous avez des questions ou souhaitez plus d'informations, n'hésitez pas à nous contacter.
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
        
        return self.send_email(user_email, subject, body_html)
    
    def send_admin_notification(self, user_data: dict):
        """
        Send notification to admin about new registration
        """
        admin_email = os.getenv("ADMIN_EMAIL", "admin@delices.com")
        enabled = os.getenv("ADMIN_NOTIFICATIONS_ENABLED", "true").lower() == "true"
        
        if not enabled:
            return False
        
        role_labels = {
            "restaurateur": "🍽️ Restaurant",
            "livreur": "🚴 Livreur",
            "client": "👤 Client"
        }
        
        role_label = role_labels.get(user_data.get("role"), user_data.get("role"))
        
        subject = f"📩 Nouvelle inscription {role_label} - Action requise"
        
        # Build specific info based on role
        specific_info = ""
        if user_data.get("role") == "restaurateur":
            specific_info = f"""
            <li><strong>Restaurant:</strong> {user_data.get('restaurant_name', 'N/A')}</li>
            <li><strong>N° Entreprise:</strong> {user_data.get('business_number', 'N/A')} ({user_data.get('business_country', 'N/A')})</li>
            <li><strong>Type de cuisine:</strong> {user_data.get('cuisine_type', 'N/A')}</li>
            <li><strong>Adresse:</strong> {user_data.get('address', 'N/A')}</li>
            """
        elif user_data.get("role") == "livreur":
            specific_info = f"""
            <li><strong>Type de véhicule:</strong> {user_data.get('vehicle_type', 'N/A')}</li>
            <li><strong>Plaque:</strong> {user_data.get('license_plate', 'N/A')}</li>
            <li><strong>Zone de livraison:</strong> {user_data.get('delivery_zone_km', 'N/A')} km</li>
            <li><strong>Disponibilités:</strong> {user_data.get('availability', 'N/A')}</li>
            """
        
        backend_url = os.getenv("BACKEND_URL", "http://localhost:8001")
        approval_link = f"{backend_url}/admin/validations"
        
        body_html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9;">
                <div style="background-color: #2563eb; padding: 20px; text-align: center;">
                    <h1 style="color: white; margin: 0;">⚠️ Nouvelle Inscription</h1>
                </div>
                
                <div style="background-color: white; padding: 30px; margin-top: 20px; border-radius: 5px;">
                    <h2 style="color: #2563eb;">{role_label}</h2>
                    
                    <div style="background-color: #eff6ff; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3 style="margin-top: 0;">📋 Informations</h3>
                        <ul style="list-style: none; padding: 0;">
                            <li><strong>Nom:</strong> {user_data.get('name', 'N/A')}</li>
                            <li><strong>Email:</strong> {user_data.get('email', 'N/A')}</li>
                            <li><strong>Téléphone:</strong> {user_data.get('phone', 'N/A')}</li>
                            {specific_info}
                            <li><strong>Date:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M')}</li>
                        </ul>
                    </div>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{approval_link}" style="background-color: #2563eb; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                            👁️ Voir & Approuver
                        </a>
                    </div>
                    
                    <div style="background-color: #fef3c7; padding: 15px; border-radius: 5px; border-left: 4px solid #f59e0b;">
                        <p style="margin: 0; color: #92400e;">
                            ⏰ <strong>Action requise:</strong> Veuillez examiner et approuver/rejeter cette inscription.
                        </p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(admin_email, subject, body_html)

# Singleton instance
email_service = EmailService()
