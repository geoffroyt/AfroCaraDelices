from fastapi import APIRouter, UploadFile, File, HTTPException, Header, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os
import uuid
import shutil
from pathlib import Path
from typing import List
from datetime import datetime, timezone
from services.auth_service import AuthService
import json

router = APIRouter(prefix="/upload", tags=["Upload"])

# Chemin relatif au projet
BASE_DIR = Path(__file__).parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

# Création récursive du dossier
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".pdf"}
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB default

async def get_db():
    from server import db
    return db

@router.post("/image")
async def upload_image(file: UploadFile = File(...)):
    """
    Upload an image file and return the URL
    """
    # Check file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Check file size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024}MB"
        )
    
    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = UPLOAD_DIR / unique_filename
    
    # Vérification supplémentaire
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Save file
    with open(file_path, "wb") as f:
        f.write(contents)
    
    # Return URL
    backend_url = os.getenv("BACKEND_URL", "http://localhost:8000")
    file_url = f"{backend_url}/uploads/{unique_filename}"
    
    return {
        "url": file_url,
        "filename": unique_filename
    }

@router.post("/documents")
async def upload_documents(
    files: List[UploadFile] = File(...),
    document_type: str = Form(...),
    authorization: str = Header(None)
):
    """
    Upload documents for user verification (restaurant/livreur)
    """
    # Authenticate user
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )
    
    token = authorization.split(" ")[1]
    payload = AuthService.decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )
    user_id = payload.get("sub")
    
    # Get user from database
    db = await get_db()
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "SELECT id, role, status, documents FROM utilisateurs WHERE id = %s",
                (user_id,)
            )
            user_row = await cursor.fetchone()
            
            if not user_row:
                raise HTTPException(status_code=404, detail="User not found")
            
            user = {
                "id": user_row[0],
                "role": user_row[1],
                "status": user_row[2],
                "documents": json.loads(user_row[3]) if user_row[3] else {}
            }
            
            # Check if user needs to upload documents
            if user.get("role") not in ["restaurateur", "livreur"]:
                raise HTTPException(
                    status_code=403,
                    detail="Only restaurants and deliverers can upload documents"
                )
            
            # Chemin relatif
            user_dir = UPLOAD_DIR / user["role"] / user_id
            user_dir.mkdir(parents=True, exist_ok=True)
            
            # Create document type subdirectory
            doc_dir = user_dir / document_type
            doc_dir.mkdir(exist_ok=True)
            
            uploaded_files = []
            
            for file in files:
                # Check file extension
                file_ext = os.path.splitext(file.filename)[1].lower()
                if file_ext not in ALLOWED_EXTENSIONS:
                    raise HTTPException(
                        status_code=400,
                        detail=f"File type not allowed for {file.filename}"
                    )
                
                # Check file size
                contents = await file.read()
                if len(contents) > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail=f"File too large: {file.filename}"
                    )
                
                # Generate unique filename
                unique_filename = f"{uuid.uuid4()}{file_ext}"
                file_path = doc_dir / unique_filename
                
                # Save file
                with open(file_path, "wb") as f:
                    f.write(contents)
                
                # Chemin relatif pour la base de données
                relative_path = f"uploads/{user['role']}/{user_id}/{document_type}/{unique_filename}"
                uploaded_files.append({
                    "filename": file.filename,
                    "path": relative_path,
                    "type": document_type,
                    "uploaded_at": datetime.now(timezone.utc).isoformat()
                })
            
            # Update user documents in database
            documents = user.get("documents", {})
            if document_type not in documents:
                documents[document_type] = []
            documents[document_type].extend(uploaded_files)
            
            # Update database
            await cursor.execute(
                """
                UPDATE utilisateurs
                SET documents = %s, documents_uploaded_at = NOW(), updated_at = NOW()
                WHERE id = %s
                """,
                (json.dumps(documents), user_id)
            )
            await conn.commit()
            
            # Insert into documents table
            for uploaded_file in uploaded_files:
                document_id = str(uuid.uuid4())
                await cursor.execute(
                    """
                    INSERT INTO documents
                    (id, user_id, type, file_path, status, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, NOW(), NOW())
                    """,
                    (document_id, user_id, document_type, uploaded_file['path'], 'pending')
                )
            await conn.commit()
            
            return {
                "message": f"{len(uploaded_files)} document(s) uploaded successfully",
                "files": uploaded_files
            }

@router.get("/documents/{user_id}")
async def get_user_documents(
    user_id: str,
    authorization: str = Header(None)
):
    """
    Get all documents for a user (admin only)
    """
    # Authenticate admin
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.split(" ")[1]
    payload = AuthService.decode_token(token)
    if payload is None or payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Get user documents
    db = await get_db()
    
    async with db.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                "SELECT id, name, role, status, documents, documents_uploaded_at FROM utilisateurs WHERE id = %s",
                (user_id,)
            )
            user_row = await cursor.fetchone()
            
            if not user_row:
                raise HTTPException(status_code=404, detail="User not found")
            
            return {
                "user_id": user_row[0],
                "user_name": user_row[1],
                "user_role": user_row[2],
                "status": user_row[3],
                "documents": json.loads(user_row[4]) if user_row[4] else {},
                "documents_uploaded_at": user_row[5]
            }

# Route pour servir les fichiers uploadés
@router.get("/uploads/{filename:path}")
async def serve_uploaded_file(filename: str):
    """
    Serve uploaded files
    """
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)
