from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from pathlib import Path
import os
import aiomysql
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Variable globale pour le pool de connexion
mysql_pool = None
db = None  # Alias pour compatibilité avec les routes

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global mysql_pool, db
    try:
        print("🔌 Initialisation de la connexion MySQL...")
        mysql_pool = await create_mysql_pool()
        db = mysql_pool  # Alias pour compatibilité
        app.state.mysql_pool = mysql_pool
        print("✅ Pool de connexion MySQL créé avec succès")
    except Exception as e:
        print(f"❌ Erreur création pool MySQL: {e}")
        mysql_pool = None
    
    yield
    
    # Shutdown
    if mysql_pool:
        mysql_pool.close()
        await mysql_pool.wait_closed()
        print("✅ Pool de connexion MySQL fermé")

# Créer l'application FastAPI avec lifespan
app = FastAPI(
    title="Délices Afro-Caraïbe API",
    description="API pour l'application de livraison de plats afro-caribéens",
    version="1.0.0",
    lifespan=lifespan
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["*"],
)

async def create_mysql_pool():
    """Crée un pool de connexions MySQL avec gestion d'erreur améliorée"""
    try:
        print("🔌 Tentative de connexion à MySQL...")
        print(f"   Host: {os.getenv('DB_HOST', 'localhost')}")
        print(f"   Port: {os.getenv('DB_PORT', '3306')}")
        print(f"   User: {os.getenv('DB_USER', 'root')}")
        print(f"   Database: {os.getenv('DB_NAME', 'delivery_bd')}")
        
        pool = await aiomysql.create_pool(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            db=os.getenv("DB_NAME", "delivery_bd"),
            minsize=1,
            maxsize=10,
            autocommit=True,
            connect_timeout=30
        )
        
        # Tester la connexion
        async with pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT 1 as test, VERSION() as version")
                result = await cursor.fetchone()
                print(f"✅ Test connexion MySQL réussi: {result}")
        
        return pool
        
    except Exception as e:
        print(f"❌ Erreur connexion MySQL: {e}")
        print("🔧 Vérifiez que:")
        print("   - MySQL est démarré")
        print("   - Les identifiants dans .env sont corrects")
        print("   - La base de données existe")
        raise e

# Configuration du dossier uploads
BASE_DIR = Path(__file__).resolve().parent
storage_dir = os.getenv("DOCUMENT_STORAGE_PATH") or "uploads"
uploads_path = Path(storage_dir) if Path(storage_dir).is_absolute() else (BASE_DIR / storage_dir)
uploads_path.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_path)), name="uploads")

# Helper pour obtenir la base de données
async def get_db():
    """Récupère le pool de connexion à la base de données"""
    global mysql_pool
    if not mysql_pool:
        raise HTTPException(
            status_code=503,
            detail="Database connection not available - Le service est en cours de démarrage ou la connexion a échoué"
        )
    return mysql_pool

# Routes de base
@app.get("/")
async def root():
    return {
        "message": "Bienvenue sur l'API Délices Afro-Caraïbe", 
        "database": "MySQL",
        "status": "online" if mysql_pool else "database_offline",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Endpoint de santé pour vérifier la connexion DB"""
    try:
        if mysql_pool:
            async with mysql_pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute("SELECT 1")
                    await cursor.fetchone()
            return {
                "status": "healthy",
                "database": "connected",
                "service": "Delices Afro-Caraibe API"
            }
        else:
            return {
                "status": "unhealthy", 
                "database": "disconnected",
                "error": "MySQL pool not initialized"
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "error",
            "error": str(e)
        }

@app.get("/debug/db")
async def debug_database():
    """Endpoint de debug pour vérifier la configuration DB"""
    return {
        "db_host": os.getenv("DB_HOST"),
        "db_port": os.getenv("DB_PORT"),
        "db_user": os.getenv("DB_USER"),
        "db_name": os.getenv("DB_NAME"),
        "pool_initialized": mysql_pool is not None
    }

# Import des routes
try:
    from routes.auth import router as auth_router
    from routes.admin import router as admin_router
    from routes.categories import router as categories_router
    from routes.analytics import router as analytics_router  # NOUVEAU
    from routes.livraisons import router as livraisons_router  # NOUVEAU
    from routes.restaurants import router as restaurants_router
    from routes.plats import router as plats_router
    from routes.commandes import router as commandes_router
    from routes.upload import router as upload_router

    # ✅ CORRECTION CRITIQUE: Inclure les routes avec les bons préfixes
    # Le router auth_router a déjà /auth dans routes/auth.py, donc on ajoute /api
    app.include_router(auth_router, prefix="/api") 
    app.include_router(admin_router, prefix="/api") 
    app.include_router(analytics_router, prefix="/api")
    app.include_router(livraisons_router, prefix="/api")
    app.include_router(categories_router, prefix="/api")
    app.include_router(restaurants_router, prefix="/api")
    app.include_router(plats_router, prefix="/api")
    app.include_router(commandes_router, prefix="/api")
    app.include_router(upload_router, prefix="/api")
    
    print("✅ Toutes les routes chargées avec succès")
    print("📋 Routes disponibles:")
    print("   - POST /api/auth/login")  # ✅ CORRIGÉ
    print("   - POST /api/auth/register")  # ✅ CORRIGÉ
    print("   - GET /api/admin/stats")
    print("   - GET /api/admin/users")
    print("   - GET /api/admin/users/pending")
    print("   - PATCH /api/admin/users/{id}/status")
    print("   - PATCH /api/admin/users/{id}/role")
    print("   - DELETE /api/admin/users/{id}")
    print("   - GET /analytics/restaurant/{restaurant_id}")  # NOUVEAU
    print("   - GET /analytics/admin/overview")  # NOUVEAU
    print("   - GET /livraisons")  # NOUVEAU
    print("   - GET /livraisons/available")  # NOUVEAU
    print("   - POST /livraisons/accept/{commande_id}")  # NOUVEAU
    print("   - PATCH /livraisons/{id}/status")  # NOUVEAU
    print("   - GET /livraisons/{id}")  # NOUVEAU
    print("   - GET /restaurants")
    print("   - GET /plats")
    print("   - POST /commandes")
    print("   - GET /commandes/{id}")
    print("   - POST /upload")
except ImportError as e:
    print(f"⚠️  Certaines routes ne sont pas disponibles: {e}")
    print(f"   Erreur détaillée: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Démarrage du serveur Delices Afro-Caraibe...")
    uvicorn.run(
        "server:app",
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        log_level="info"
    )