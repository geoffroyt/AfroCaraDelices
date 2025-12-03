from fastapi import APIRouter, HTTPException, status, Depends, Request
from motor.motor_asyncio import AsyncIOMotorDatabase
from models.paiement import Paiement, PaiementCreate, PaiementResponse, PaiementStatus
from services.stripe_service import StripeService
from typing import Dict
from datetime import datetime, timezone
import os
import stripe

router = APIRouter(prefix="/paiements", tags=["Paiements"])

async def get_db():
    from server import db
    return db

@router.post("/create-payment-intent")
async def create_payment_intent(
    commande_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Create a Stripe Payment Intent for an order"""
    # Get the order
    commande = await db.commandes.find_one({"id": commande_id})
    if not commande:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Commande not found"
        )
    
    # Check if payment already exists
    existing_payment = await db.paiements.find_one({"commande_id": commande_id})
    if existing_payment and existing_payment.get("status") == PaiementStatus.REUSSI:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment already completed for this order"
        )
    
    # Create payment intent with Stripe
    amount_cents = int(commande["total_price"] * 100)  # Convert to cents
    
    stripe_result = await StripeService.create_payment_intent(
        amount=amount_cents,
        currency="eur",
        metadata={
            "commande_id": commande_id,
            "client_id": commande.get("client_id")
        }
    )
    
    if "error" in stripe_result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Stripe error: {stripe_result['error']}"
        )
    
    # Create or update payment record
    payment_data = {
        "commande_id": commande_id,
        "client_id": commande.get("client_id", "unknown"),
        "amount": commande["total_price"],
        "currency": "EUR",
        "stripe_payment_intent_id": stripe_result["payment_intent_id"],
        "status": PaiementStatus.EN_ATTENTE
    }
    
    if existing_payment:
        # Update existing payment
        await db.paiements.update_one(
            {"id": existing_payment["id"]},
            {"$set": {
                **payment_data,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
        payment_id = existing_payment["id"]
    else:
        # Create new payment
        paiement = Paiement(**payment_data)
        payment_doc = paiement.model_dump()
        payment_doc['created_at'] = payment_doc['created_at'].isoformat()
        payment_doc['updated_at'] = payment_doc['updated_at'].isoformat()
        await db.paiements.insert_one(payment_doc)
        payment_id = paiement.id
    
    # Update order with payment_id
    await db.commandes.update_one(
        {"id": commande_id},
        {"$set": {"payment_id": payment_id}}
    )
    
    return {
        "client_secret": stripe_result["client_secret"],
        "payment_id": payment_id,
        "amount": commande["total_price"]
    }

@router.post("/confirm/{payment_id}")
async def confirm_payment(
    payment_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Confirm a payment after Stripe processing"""
    # Get payment
    payment = await db.paiements.find_one({"id": payment_id})
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    # Check payment status with Stripe
    stripe_result = await StripeService.confirm_payment(
        payment["stripe_payment_intent_id"]
    )
    
    if "error" in stripe_result:
        # Update payment as failed
        await db.paiements.update_one(
            {"id": payment_id},
            {"$set": {
                "status": PaiementStatus.ECHOUE,
                "failure_message": stripe_result["error"],
                "updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Payment failed: {stripe_result['error']}"
        )
    
    # Update payment status
    new_status = PaiementStatus.REUSSI if stripe_result["status"] == "succeeded" else PaiementStatus.EN_COURS
    
    await db.paiements.update_one(
        {"id": payment_id},
        {"$set": {
            "status": new_status,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    
    # If successful, update order status
    if new_status == PaiementStatus.REUSSI:
        from models.commande import CommandeStatus
        await db.commandes.update_one(
            {"id": payment["commande_id"]},
            {"$set": {
                "status": CommandeStatus.CONFIRMEE,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
        
        # TODO: Send confirmation notification
    
    return {
        "status": new_status,
        "payment_id": payment_id,
        "commande_id": payment["commande_id"]
    }

@router.get("/{payment_id}", response_model=PaiementResponse)
async def get_payment(payment_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Get payment details"""
    payment = await db.paiements.find_one({"id": payment_id}, {"_id": 0})
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    # Convert ISO strings to datetime
    if isinstance(payment.get('created_at'), str):
        payment['created_at'] = datetime.fromisoformat(payment['created_at'])
    if isinstance(payment.get('updated_at'), str):
        payment['updated_at'] = datetime.fromisoformat(payment['updated_at'])
    
    return payment

@router.post("/webhook")
async def stripe_webhook(request: Request, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Handle Stripe webhooks"""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    webhook_secret = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle the event
    if event["type"] == "payment_intent.succeeded":
        payment_intent = event["data"]["object"]
        commande_id = payment_intent["metadata"].get("commande_id")
        
        if commande_id:
            # Update payment status
            await db.paiements.update_one(
                {"stripe_payment_intent_id": payment_intent["id"]},
                {"$set": {
                    "status": PaiementStatus.REUSSI,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }}
            )
            
            # Update order status
            from models.commande import CommandeStatus
            await db.commandes.update_one(
                {"id": commande_id},
                {"$set": {
                    "status": CommandeStatus.CONFIRMEE,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }}
            )
    
    elif event["type"] == "payment_intent.payment_failed":
        payment_intent = event["data"]["object"]
        await db.paiements.update_one(
            {"stripe_payment_intent_id": payment_intent["id"]},
            {"$set": {
                "status": PaiementStatus.ECHOUE,
                "failure_message": payment_intent.get("last_payment_error", {}).get("message"),
                "updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
    
    return {"status": "success"}
