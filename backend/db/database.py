from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import text
from os import getenv
from dotenv import load_dotenv

load_dotenv()

# URL de connexion MySQL basée sur votre .env
DATABASE_URL = getenv("DATABASE_URL")
if not DATABASE_URL:
    # Construction depuis les variables individuelles
    DB_HOST = getenv("DB_HOST", "localhost")
    DB_PORT = getenv("DB_PORT", "3306")
    DB_USER = getenv("DB_USER", "root")
    DB_PASSWORD = getenv("DB_PASSWORD", "4321")
    DB_NAME = getenv("DB_NAME", "delivery_bd")
    
    DATABASE_URL = f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_async_engine(
    DATABASE_URL, 
    echo=True,  # Activez les logs SQL pour le débogage
    future=True,
    pool_pre_ping=True,
    pool_recycle=3600
)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session

# Fonction pour tester la connexion
async def test_connection():
    async with AsyncSessionLocal() as session:
        try:
            await session.execute(text("SELECT 1"))
            print("✅ Connexion MySQL réussie")
            return True
        except Exception as e:
            print(f"❌ Erreur de connexion MySQL: {e}")
            return False