from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, timezone
import uuid

class PlatBase(BaseModel):
    name: str
    description: str
    price: float
    category: str
    image: Optional[str] = None  # Changed from image_url to match DB
    is_vegetarian: bool = False
    is_vegan: bool = False
    is_spicy: bool = False
    allergens: List[str] = []
    preparation_time: Optional[int] = None  # in minutes

class PlatCreate(PlatBase):
    restaurant_id: str

class Plat(PlatBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    restaurant_id: str
    is_available: bool = True
    popular_count: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PlatResponse(BaseModel):
    """Response model matching database structure"""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    restaurant_id: str
    name: str
    description: str
    price: float
    category: str
    image: Optional[str] = None
    is_available: bool
    is_vegetarian: bool
    is_vegan: bool
    is_spicy: bool
    allergens: List[str] = []
    popular_count: int
    preparation_time: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    # Removed rating and total_reviews as they don't exist in DB