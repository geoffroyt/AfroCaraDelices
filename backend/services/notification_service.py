import os
from typing import Optional
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from twilio.rest import Client
import logging

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self):
        # SendGrid configuration
        self.sendgrid_api_key = os.environ.get("SENDGRID_API_KEY", "")
        self.sendgrid_from_email = os.environ.get("SENDGRID_FROM_EMAIL", "noreply@delicesafrocaraibe.com")
        
        # Twilio configuration
        self.twilio_account_sid = os.environ.get("TWILIO_ACCOUNT_SID", "")
        self.twilio_auth_token = os.environ.get("TWILIO_AUTH_TOKEN", "")
        self.twilio_phone_number = os.environ.get("TWILIO_PHONE_NUMBER", "")
        
        self.sg_client = None
        self.twilio_client = None
        
        if self.sendgrid_api_key:
            self.sg_client = SendGridAPIClient(self.sendgrid_api_key)
        
        if self.twilio_account_sid and self.twilio_auth_token:
            self.twilio_client = Client(self.twilio_account_sid, self.twilio_auth_token)
    
    async def send_email(self, to_email: str, subject: str, html_content: str) -> bool:
        """Send an email using SendGrid"""
        if not self.sg_client:
            logger.warning("SendGrid not configured, skipping email")
            return False
        
        try:
            message = Mail(
                from_email=self.sendgrid_from_email,
                to_emails=to_email,
                subject=subject,
                html_content=html_content
            )
            response = self.sg_client.send(message)
            logger.info(f"Email sent to {to_email}, status: {response.status_code}")
            return response.status_code in [200, 201, 202]
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
    
    async def send_sms(self, to_phone: str, message: str) -> bool:
        """Send an SMS using Twilio"""
        if not self.twilio_client:
            logger.warning("Twilio not configured, skipping SMS")
            return False
        
        try:
            message = self.twilio_client.messages.create(
                body=message,
                from_=self.twilio_phone_number,
                to=to_phone
            )
            logger.info(f"SMS sent to {to_phone}, SID: {message.sid}")
            return True
        except Exception as e:
            logger.error(f"Failed to send SMS: {str(e)}")
            return False
    
    async def send_order_confirmation(self, user_email: str, user_phone: str, order_id: str, total: float):
        """Send order confirmation via email and SMS"""
        # Email
        email_subject = f"Confirmation de commande #{order_id}"
        email_html = f"""
        <h1>Merci pour votre commande!</h1>
        <p>Votre commande #{order_id} a été confirmée.</p>
        <p>Montant total: {total:.2f} €</p>
        <p>Vous recevrez une notification dès que votre commande sera prête.</p>
        """
        await self.send_email(user_email, email_subject, email_html)
        
        # SMS
        sms_message = f"Délices Afro-Caraïbe: Votre commande #{order_id} ({total:.2f}€) a été confirmée!"
        await self.send_sms(user_phone, sms_message)
    
    async def send_order_status_update(self, user_email: str, user_phone: str, order_id: str, status: str):
        """Send order status update notification"""
        status_messages = {
            "confirmee": "a été confirmée par le restaurant",
            "en_preparation": "est en cours de préparation",
            "prete": "est prête et attend le livreur",
            "en_livraison": "est en cours de livraison",
            "livree": "a été livrée"
        }
        
        message = status_messages.get(status, "a été mise à jour")
        
        # SMS notification
        sms_message = f"Délices Afro-Caraïbe: Votre commande #{order_id} {message}!"
        await self.send_sms(user_phone, sms_message)
