import stripe
import os
from typing import Dict, Optional

stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "")

class StripeService:
    @staticmethod
    async def create_payment_intent(amount: int, currency: str = "eur", metadata: Optional[Dict] = None) -> Dict:
        """Create a Stripe Payment Intent
        
        Args:
            amount: Amount in cents (e.g., 1000 = 10.00 EUR)
            currency: Currency code (default: eur)
            metadata: Additional metadata
        
        Returns:
            Payment Intent object
        """
        try:
            intent = stripe.PaymentIntent.create(
                amount=amount,
                currency=currency,
                metadata=metadata or {},
                automatic_payment_methods={"enabled": True}
            )
            return {
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id,
                "status": intent.status
            }
        except stripe.error.StripeError as e:
            return {
                "error": str(e),
                "status": "failed"
            }
    
    @staticmethod
    async def confirm_payment(payment_intent_id: str) -> Dict:
        """Confirm a payment intent"""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                "status": intent.status,
                "amount": intent.amount,
                "payment_intent_id": intent.id
            }
        except stripe.error.StripeError as e:
            return {
                "error": str(e),
                "status": "failed"
            }
    
    @staticmethod
    async def create_refund(payment_intent_id: str, amount: Optional[int] = None) -> Dict:
        """Create a refund for a payment
        
        Args:
            payment_intent_id: The payment intent to refund
            amount: Amount to refund in cents (None = full refund)
        """
        try:
            refund_data = {"payment_intent": payment_intent_id}
            if amount:
                refund_data["amount"] = amount
            
            refund = stripe.Refund.create(**refund_data)
            return {
                "refund_id": refund.id,
                "status": refund.status,
                "amount": refund.amount
            }
        except stripe.error.StripeError as e:
            return {
                "error": str(e),
                "status": "failed"
            }
