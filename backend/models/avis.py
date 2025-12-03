from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone
import uuid

class AvisBase(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None

class AvisCreate(AvisBase):
    restaurant_id: str
    commande_id: str

class Avis(AvisBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    restaurant_id: str
    commande_id: str
    response: Optional[str] = None  # Restaurant response
    is_verified: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AvisResponse(AvisBase):
    id: str
    client_id: str
    restaurant_id: str
    commande_id: str
    response: Optional[str]
    is_verified: bool
    created_at: datetime
