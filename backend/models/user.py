from pydantic import BaseModel, Field, EmailStr, ConfigDict, validator
from typing import Optional, Dict, List
from enum import Enum
from datetime import datetime, timezone
import uuid

class UserRole(str, Enum):
    CLIENT = "client"
    RESTAURATEUR = "restaurateur"
    LIVREUR = "livreur"
    ADMIN = "admin"

class UserStatus(str, Enum):
    # Ces valeurs doivent correspondre exactement à l'ENUM dans la base de données
    PENDING = "pending"  # Correspond à 'pending' dans MySQL
    ACTIVE = "active"    # Correspond à 'active' dans MySQL  
    CLIENT_ACTIVE = "client_active"  # Correspond à 'client_active' dans MySQL
    REJECTED = "rejected"  # Correspond à 'rejected' dans MySQL
    SUSPENDED = "suspended"  # Correspond à 'suspended' dans MySQL
    DOCUMENTS_PENDING = "documents_pending"  # Correspond à 'documents_pending' dans MySQL

class VehicleType(str, Enum):
    BIKE = "vélo"
    SCOOTER = "scooter"
    MOTORCYCLE = "motocyclette"
    CAR = "voiture"

class UserBase(BaseModel):
    email: EmailStr
    name: str
    phone: str
    role: UserRole = UserRole.CLIENT
    address: Optional[str] = None
    profile_image: Optional[str] = None
    documents: Optional[Dict] = None  # For restaurateur/livreur documents
    
    # Restaurant specific fields
    restaurant_name: Optional[str] = None
    business_number: Optional[str] = None  # SIRET/BCE/IDE/etc
    business_country: Optional[str] = None  # FR/BE/CH/etc
    cuisine_type: Optional[str] = None
    seating_capacity: Optional[int] = None
    opening_hours: Optional[str] = None
    restaurant_description: Optional[str] = None
    
    # Livreur specific fields
    vehicle_type: Optional[VehicleType] = None
    license_plate: Optional[str] = None
    delivery_zone_km: Optional[int] = None
    availability: Optional[str] = None

class UserCreate(UserBase):
    password: str

    @validator('password')
    def validate_password_length(cls, v):
        """Valider la longueur du mot de passe pour bcrypt"""
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Password cannot be longer than 72 bytes when encoded')
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    email: Optional[EmailStr] = None
    profile_image: Optional[str] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = None

    @validator('new_password')
    def validate_new_password_length(cls, v):
        """Valider la longueur du nouveau mot de passe pour bcrypt"""
        if v and len(v.encode('utf-8')) > 72:
            raise ValueError('Password cannot be longer than 72 bytes when encoded')
        return v

class User(UserBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    password_hash: str
    is_active: bool = True
    is_verified: bool = False
    status: UserStatus = UserStatus.PENDING
    rejection_reason: Optional[str] = None
    documents_uploaded_at: Optional[datetime] = None
    approval_deadline: Optional[datetime] = None
    oauth_provider: Optional[str] = None
    oauth_id: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserResponse(UserBase):
    id: str
    is_active: bool
    is_verified: bool
    status: UserStatus
    created_at: datetime
    updated_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse