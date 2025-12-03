from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from enum import Enum
from datetime import datetime, timezone
import uuid

class PaiementStatus(str, Enum):
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    REUSSI = "reussi"
    ECHOUE = "echoue"
    REMBOURSE = "rembourse"

class PaiementBase(BaseModel):
    amount: float
    currency: str = "EUR"

class PaiementCreate(PaiementBase):
    commande_id: str

class Paiement(PaiementBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    commande_id: str
    client_id: str
    status: PaiementStatus = PaiementStatus.EN_ATTENTE
    stripe_payment_intent_id: Optional[str] = None
    stripe_payment_method_id: Optional[str] = None
    failure_message: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PaiementResponse(PaiementBase):
    id: str
    commande_id: str
    client_id: str
    status: PaiementStatus
    stripe_payment_intent_id: Optional[str]
    created_at: datetime
    updated_at: datetime
