from fastapi import APIRouter, HTTPException, status, Depends, Header
from models.user import UserCreate, UserLogin, UserResponse, TokenResponse, UserUpdate, UserStatus, UserRole
from services.auth_service import AuthService
from services.email_service import email_service
from datetime import datetime, timezone, timedelta
import httpx
import os
import uuid

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Helper to get database pool
async def get_db():
    from server import db
    return db

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db = Depends(get_db)):
    """Register a new user with multi-type support"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "SELECT id FROM utilisateurs WHERE email = %s",
                (user_data.email,)
            )
            existing_user = await cursor.fetchone()
            
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
            
            # Hash password
            password_hash = AuthService.hash_password(user_data.password)
            
            # Generate user ID
            user_id = str(uuid.uuid4())
            
            # Set status based on role
            if user_data.role == UserRole.CLIENT:
                user_status = UserStatus.CLIENT_ACTIVE
                is_active = True
                is_verified = True
            elif user_data.role in [UserRole.RESTAURATEUR, UserRole.LIVREUR]:
                user_status = UserStatus.PENDING
                is_active = False
                is_verified = False
            else:  # ADMIN
                user_status = UserStatus.ACTIVE
                is_active = True
                is_verified = True
            
            # Insert user into database
            await cursor.execute(
                """
                INSERT INTO utilisateurs 
                (id, email, name, phone, password_hash, role, status, is_active, is_verified, 
                 address, profile_image, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                """,
                (
                    user_id,
                    user_data.email,
                    user_data.name,
                    user_data.phone,
                    password_hash,
                    user_data.role.value,
                    user_status.value,
                    is_active,
                    is_verified,
                    user_data.address or None,
                    user_data.profile_image or None
                )
            )
            await conn.commit()
            
            # Send admin notification for restaurant/livreur
            if user_data.role in [UserRole.RESTAURATEUR, UserRole.LIVREUR]:
                try:
                    user_doc = {
                        "id": user_id,
                        "email": user_data.email,
                        "name": user_data.name,
                        "role": user_data.role.value
                    }
                    email_service.send_admin_notification(user_doc)
                except Exception as e:
                    print(f"Failed to send admin notification: {e}")
            
            # Create tokens
            token_data = {"sub": user_id, "email": user_data.email, "role": user_data.role.value}
            access_token = AuthService.create_access_token(token_data)
            refresh_token = AuthService.create_refresh_token(token_data)
            
            # Create response
            user_response = UserResponse(
                id=user_id,
                email=user_data.email,
                name=user_data.name,
                phone=user_data.phone,
                role=user_data.role,
                status=user_status,
                is_active=is_active,
                is_verified=is_verified,
                address=user_data.address,
                profile_image=user_data.profile_image,
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc)
            )
            
            return TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                user=user_response
            )

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db = Depends(get_db)):
    """Login with email and password"""
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Find user
            await cursor.execute(
                """
                SELECT id, email, name, phone, password_hash, role, status, is_active, 
                       is_verified, address, profile_image, created_at, updated_at
                FROM utilisateurs 
                WHERE email = %s
                """,
                (credentials.email,)
            )
            user_row = await cursor.fetchone()
            
            if not user_row:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Incorrect email or password"
                )
            
            # Map row to dict
            user_doc = {
                "id": user_row[0],
                "email": user_row[1],
                "name": user_row[2],
                "phone": user_row[3],
                "password_hash": user_row[4],
                "role": user_row[5],
                "status": user_row[6],
                "is_active": user_row[7],
                "is_verified": user_row[8],
                "address": user_row[9],
                "profile_image": user_row[10],
                "created_at": user_row[11],
                "updated_at": user_row[12]
            }
            
            # Vérifier si le hash est valide
            if not user_doc["password_hash"] or user_doc["password_hash"] == "hashed_password":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid password configuration. Please reset your password."
                )
            
            # Verify password
            if not AuthService.verify_password(credentials.password, user_doc["password_hash"]):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Incorrect email or password"
                )
            
            # Check if user is active
            if not user_doc.get("is_active", True):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="User account is inactive"
                )
            
            # Convertir le statut de la base de données vers l'Enum
            try:
                status_enum = UserStatus(user_doc["status"])
            except ValueError:
                # Fallback si le statut n'est pas reconnu
                status_enum = UserStatus.PENDING
            
            # Create tokens
            token_data = {"sub": user_doc["id"], "email": user_doc["email"], "role": user_doc["role"]}
            access_token = AuthService.create_access_token(token_data)
            refresh_token = AuthService.create_refresh_token(token_data)
            
            # Create response
            user_response = UserResponse(
                id=user_doc["id"],
                email=user_doc["email"],
                name=user_doc["name"],
                phone=user_doc["phone"],
                role=UserRole(user_doc["role"]),
                status=status_enum,
                is_active=user_doc["is_active"],
                is_verified=user_doc["is_verified"],
                address=user_doc.get("address"),
                profile_image=user_doc.get("profile_image"),
                created_at=user_doc["created_at"],
                updated_at=user_doc["updated_at"]
            )
            
            return TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                user=user_response
            )
@router.post("/refresh", response_model=dict)
async def refresh_token(refresh_token: str):
    """Refresh access token using refresh token"""
    payload = AuthService.decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    # Create new access token
    token_data = {
        "sub": payload.get("sub"),
        "email": payload.get("email"),
        "role": payload.get("role")
    }
    access_token = AuthService.create_access_token(token_data)
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.post("/oauth/google")
async def oauth_google(token: dict, db = Depends(get_db)):
    """OAuth login with Google"""
    # Verify Google token
    google_token = token.get("credential")
    if not google_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google token required"
        )
    
    try:
        # Verify token with Google
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://oauth2.googleapis.com/tokeninfo?id_token={google_token}"
            )
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid Google token"
                )
            
            google_data = response.json()
            email = google_data.get("email")
            name = google_data.get("name")
            google_id = google_data.get("sub")
            
            async with db.acquire() as conn:
                async with conn.cursor() as cursor:
                    # Check if user exists
                    await cursor.execute(
                        """
                        SELECT id, email, name, phone, role, status, is_active, 
                               is_verified, address, profile_image, created_at, updated_at
                        FROM utilisateurs 
                        WHERE email = %s
                        """,
                        (email,)
                    )
                    user_row = await cursor.fetchone()
                    
                    if not user_row:
                        # Create new user
                        user_id = str(uuid.uuid4())
                        await cursor.execute(
                            """
                            INSERT INTO utilisateurs 
                            (id, email, name, phone, password_hash, role, status, is_active, 
                             is_verified, oauth_provider, oauth_id, created_at, updated_at)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                            """,
                            (
                                user_id,
                                email,
                                name,
                                "",  # Phone will be updated later
                                "",  # OAuth users don't have password
                                UserRole.CLIENT.value,
                                UserStatus.CLIENT_ACTIVE.value,
                                True,
                                True,
                                "google",
                                google_id
                            )
                        )
                        await conn.commit()
                        
                        user_doc = {
                            "id": user_id,
                            "email": email,
                            "name": name,
                            "phone": "",
                            "role": UserRole.CLIENT.value,
                            "status": UserStatus.CLIENT_ACTIVE.value,
                            "is_active": True,
                            "is_verified": True,
                            "created_at": datetime.now(timezone.utc),
                            "updated_at": datetime.now(timezone.utc)
                        }
                    else:
                        user_doc = {
                            "id": user_row[0],
                            "email": user_row[1],
                            "name": user_row[2],
                            "phone": user_row[3],
                            "role": user_row[4],
                            "status": user_row[5],
                            "is_active": user_row[6],
                            "is_verified": user_row[7],
                            "address": user_row[8],
                            "profile_image": user_row[9],
                            "created_at": user_row[10],
                            "updated_at": user_row[11]
                        }
                    
                    # Create tokens
                    token_data = {"sub": user_doc["id"], "email": user_doc["email"], "role": user_doc["role"]}
                    access_token = AuthService.create_access_token(token_data)
                    refresh_token = AuthService.create_refresh_token(token_data)
                    
                    user_response = UserResponse(
                        id=user_doc["id"],
                        email=user_doc["email"],
                        name=user_doc["name"],
                        phone=user_doc.get("phone", ""),
                        role=UserRole(user_doc["role"]),
                        status=UserStatus(user_doc["status"]),
                        is_active=user_doc["is_active"],
                        is_verified=user_doc["is_verified"],
                        address=user_doc.get("address"),
                        profile_image=user_doc.get("profile_image"),
                        created_at=user_doc.get("created_at", datetime.now(timezone.utc)),
                        updated_at=user_doc.get("updated_at", datetime.now(timezone.utc))
                    )
                    
                    return TokenResponse(
                        access_token=access_token,
                        refresh_token=refresh_token,
                        user=user_response
                    )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OAuth failed: {str(e)}"
        )

@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    authorization: str = Header(None),
    db = Depends(get_db)
):
    """Update current user information"""
    # Extract user ID from token
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    token = authorization.split(" ")[1]
    payload = AuthService.decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    user_id = payload.get("sub")
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            # Get current user from database
            await cursor.execute(
                """
                SELECT id, email, name, phone, password_hash, role, status, is_active, 
                       is_verified, address, profile_image, created_at, updated_at
                FROM utilisateurs 
                WHERE id = %s
                """,
                (user_id,)
            )
            user_row = await cursor.fetchone()
            
            if not user_row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            current_user = {
                "id": user_row[0],
                "email": user_row[1],
                "name": user_row[2],
                "phone": user_row[3],
                "password_hash": user_row[4],
                "role": user_row[5],
                "status": user_row[6],
                "is_active": user_row[7],
                "is_verified": user_row[8],
                "address": user_row[9],
                "profile_image": user_row[10],
                "created_at": user_row[11],
                "updated_at": user_row[12]
            }
            
            # Prepare update data
            update_fields = []
            update_values = []
            
            if user_update.name is not None:
                update_fields.append("name = %s")
                update_values.append(user_update.name)
            
            if user_update.phone is not None:
                update_fields.append("phone = %s")
                update_values.append(user_update.phone)
            
            if user_update.address is not None:
                update_fields.append("address = %s")
                update_values.append(user_update.address)
            
            if user_update.profile_image is not None:
                update_fields.append("profile_image = %s")
                update_values.append(user_update.profile_image)
            
            if user_update.email is not None and user_update.email != current_user["email"]:
                # Check if new email is already taken
                await cursor.execute(
                    "SELECT id FROM utilisateurs WHERE email = %s AND id != %s",
                    (user_update.email, user_id)
                )
                existing = await cursor.fetchone()
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Email already in use"
                    )
                update_fields.append("email = %s")
                update_values.append(user_update.email)
            
            # Handle password change
            if user_update.new_password:
                if not user_update.current_password:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Current password is required to set a new password"
                    )
                
                # Verify current password
                if not AuthService.verify_password(user_update.current_password, current_user["password_hash"]):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Current password is incorrect"
                    )
                
                # Hash new password
                update_fields.append("password_hash = %s")
                update_values.append(AuthService.hash_password(user_update.new_password))
            
            if not update_fields:
                # No updates provided
                return UserResponse(
                    id=current_user["id"],
                    email=current_user["email"],
                    name=current_user["name"],
                    phone=current_user["phone"],
                    role=UserRole(current_user["role"]),
                    status=UserStatus(current_user["status"]),
                    is_active=current_user["is_active"],
                    is_verified=current_user["is_verified"],
                    address=current_user.get("address"),
                    profile_image=current_user.get("profile_image"),
                    created_at=current_user["created_at"],
                    updated_at=current_user["updated_at"]
                )
            
            # Add updated timestamp
            update_fields.append("updated_at = NOW()")
            
            # Update user in database
            update_query = f"UPDATE utilisateurs SET {', '.join(update_fields)} WHERE id = %s"
            update_values.append(user_id)
            await cursor.execute(update_query, tuple(update_values))
            await conn.commit()
            
            # Fetch updated user
            await cursor.execute(
                """
                SELECT id, email, name, phone, role, status, is_active, 
                       is_verified, address, profile_image, created_at, updated_at
                FROM utilisateurs 
                WHERE id = %s
                """,
                (user_id,)
            )
            updated_row = await cursor.fetchone()
            
            return UserResponse(
                id=updated_row[0],
                email=updated_row[1],
                name=updated_row[2],
                phone=updated_row[3],
                role=UserRole(updated_row[4]),
                status=UserStatus(updated_row[5]),
                is_active=updated_row[6],
                is_verified=updated_row[7],
                address=updated_row[8],
                profile_image=updated_row[9],
                created_at=updated_row[10],
                updated_at=updated_row[11]
            )