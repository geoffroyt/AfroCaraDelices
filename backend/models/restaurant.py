from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
import uuid

class Location(BaseModel):
    """Location model for future use"""
    latitude: float
    longitude: float
    address: str

class RestaurantBase(BaseModel):
    name: str
    description: str
    address: str  # Simple string address
    phone: str
    email: Optional[str] = None
    image: Optional[str] = None
    categories: List[str] = []

class RestaurantCreate(RestaurantBase):
    pass

class Restaurant(RestaurantBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str
    rating: float = 0.0
    total_reviews: int = 0
    is_open: bool = True
    delivery_time: str = "30-45 min"  # String format from database
    min_order: float = 0.0
    delivery_fee: float = 2.50
    opening_hours: Dict[str, str] = {}
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class RestaurantResponse(BaseModel):
    """Response model matching database structure"""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    owner_id: str
    name: str
    description: str
    address: str
    phone: str
    email: Optional[str] = None
    image: Optional[str] = None
    categories: List[str] = []
    is_open: bool
    rating: float
    total_reviews: int
    delivery_fee: float
    min_order: float
    delivery_time: str  # String format like "25-40 min"
    opening_hours: Dict[str, str] = {}
    created_at: datetime
    updated_at: datetime