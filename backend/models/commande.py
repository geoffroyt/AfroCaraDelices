from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from enum import Enum
from datetime import datetime, timezone
import uuid

class CommandeStatus(str, Enum):
    EN_ATTENTE = "en_attente"
    CONFIRMEE = "confirmee"
    EN_PREPARATION = "en_preparation"
    PRETE = "prete"
    EN_LIVRAISON = "en_livraison"
    LIVREE = "livree"
    ANNULEE = "annulee"

class LigneCommande(BaseModel):
    plat_id: str
    plat_name: Optional[str] = None  # Optionnel pour compatibilité
    name: Optional[str] = None  # Accepter aussi 'name' du frontend
    quantity: int
    price: float
    subtotal: Optional[float] = None  # Calculé automatiquement si non fourni
    
    def model_post_init(self, __context) -> None:
        # Si plat_name n'est pas fourni mais name l'est, utiliser name
        if not self.plat_name and self.name:
            self.plat_name = self.name
        # Calculer subtotal si non fourni
        if self.subtotal is None:
            self.subtotal = self.price * self.quantity

class CommandeBase(BaseModel):
    items: List[LigneCommande]
    delivery_address: str
    notes: Optional[str] = None
    delivery_instructions: Optional[str] = None
    payment_method: Optional[str] = "card"

class CommandeCreate(CommandeBase):
    restaurant_id: str

class Commande(CommandeBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_id: str
    restaurant_id: str
    status: CommandeStatus = CommandeStatus.EN_ATTENTE
    subtotal: float
    delivery_fee: float
    total_price: float
    payment_id: Optional[str] = None
    livraison_id: Optional[str] = None
    estimated_delivery_time: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CommandeResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    client_id: str
    restaurant_id: str
    status: str  # Accepter n'importe quel string au lieu de l'enum
    items: List[LigneCommande]
    subtotal: float
    delivery_fee: float
    total: Optional[float] = None  # Accepter 'total' de la DB
    total_price: Optional[float] = None  # Garder pour compatibilité
    delivery_address: str
    delivery_instructions: Optional[str] = None
    payment_method: Optional[str] = None
    payment_id: Optional[str] = None
    payment_status: Optional[str] = None
    livraison_id: Optional[str] = None
    estimated_delivery_time: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    def model_post_init(self, __context) -> None:
        # Synchroniser total et total_price
        if self.total and not self.total_price:
            self.total_price = self.total
        elif self.total_price and not self.total:
            self.total = self.total_price
