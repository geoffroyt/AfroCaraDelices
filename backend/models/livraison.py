from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone
from enum import Enum
import uuid

class LivraisonStatus(str, Enum):
    ASSIGNED = "assigned"
    PICKED_UP = "picked_up"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class LivraisonBase(BaseModel):
    pickup_address: str
    delivery_address: str
    distance_km: Optional[float] = None
    delivery_fee: float = 2.50
    notes: Optional[str] = None

class LivraisonCreate(LivraisonBase):
    commande_id: str
    livreur_id: str

class Livraison(LivraisonBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    commande_id: str
    livreur_id: str
    status: LivraisonStatus = LivraisonStatus.ASSIGNED
    pickup_time: Optional[datetime] = None
    delivery_time: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class LivraisonResponse(BaseModel):
    """Response model for livraison"""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    commande_id: str
    livreur_id: str
    status: str
    pickup_address: str
    delivery_address: str
    pickup_time: Optional[datetime] = None
    delivery_time: Optional[datetime] = None
    distance_km: Optional[float] = None
    delivery_fee: float
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class LivraisonStatusUpdate(BaseModel):
    status: LivraisonStatus