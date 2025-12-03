"""
Script to populate the MySQL database with test data
Run: python seed_data.py
"""
import asyncio
import sys
import os
from pathlib import Path
import uuid
from datetime import datetime, timezone
from dotenv import load_dotenv

# Add parent directory to path and load environment
sys.path.insert(0, str(Path(__file__).parent.parent))
load_dotenv(str(Path(__file__).parent.parent / '.env'))

from services.auth_service import AuthService
import aiomysql

async def seed_database():
    """Populate MySQL database with test data"""
    
    print("🌱 Starting MySQL database seeding...")
    
    # Database connection configuration with fallbacks
    db_config = {
        'host': os.environ.get('DB_HOST', 'localhost'),
        'port': int(os.environ.get('DB_PORT', 3306)),
        'user': os.environ.get('DB_USER', 'root'),
        'password': os.environ.get('DB_PASSWORD', ''),
        'db': os.environ.get('DB_NAME', 'delivery_bd'),
        'charset': 'utf8mb4',
        'autocommit': False
    }
    
    # Debug: Show connection info (sans le mot de passe)
    print(f"🔧 Connection info: host={db_config['host']}, port={db_config['port']}, user={db_config['user']}, db={db_config['db']}")
    
    conn = None
    try:
        # Connect to MySQL
        print("🔌 Connecting to MySQL database...")
        conn = await aiomysql.connect(**db_config)
        
        async with conn.cursor() as cursor:
            print("🗑️  Clearing existing data...")
            
            # Clear data in correct order (respecting foreign keys)
            await cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            
            tables_to_clear = [
                'livraisons', 'commandes', 'plats', 'restaurants', 
                'documents', 'notifications', 'analytics', 'utilisateurs'
            ]
            
            for table in tables_to_clear:
                try:
                    await cursor.execute(f"TRUNCATE TABLE {table}")
                    print(f"   ✅ Cleared {table}")
                except Exception as e:
                    print(f"   ⚠️  Could not clear {table}: {e}")
            
            await cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
            
            # Create test users
            print("\n👥 Creating test users...")
            users = []
            
            # Admin
            admin_id = str(uuid.uuid4())
            admin_password_hash = AuthService.hash_password("password123")
            users.append((
                admin_id, "admin@test.com", "Administrateur", "+33601020304", 
                admin_password_hash, "admin", "active", True, True,
                "10 Rue de l'Admin, 75001 Paris", None, datetime.now(), datetime.now()
            ))
            
            # Client
            client_id = str(uuid.uuid4())
            client_password_hash = AuthService.hash_password("password123")
            users.append((
                client_id, "client@test.com", "Marie Dupont", "+33612345678",
                client_password_hash, "client", "client_active", True, True,
                "10 Rue de Rivoli, 75001 Paris", None, datetime.now(), datetime.now()
            ))
            
            # Restaurateurs
            resto1_owner_id = str(uuid.uuid4())
            resto1_password_hash = AuthService.hash_password("password123")
            users.append((
                resto1_owner_id, "resto1@test.com", "Jean-Pierre Martin", "+33623456789",
                resto1_password_hash, "restaurateur", "active", True, True,
                "25 Avenue des Champs-Élysées, 75008 Paris", None, datetime.now(), datetime.now()
            ))
            
            resto2_owner_id = str(uuid.uuid4())
            resto2_password_hash = AuthService.hash_password("password123")
            users.append((
                resto2_owner_id, "resto2@test.com", "Fatou Diallo", "+33634567890",
                resto2_password_hash, "restaurateur", "active", True, True,
                "50 Boulevard Saint-Germain, 75005 Paris", None, datetime.now(), datetime.now()
            ))
            
            # Livreurs
            livreur1_id = str(uuid.uuid4())
            livreur1_password_hash = AuthService.hash_password("password123")
            users.append((
                livreur1_id, "livreur1@test.com", "Ahmed Ben Salah", "+33645678901",
                livreur1_password_hash, "livreur", "active", True, True,
                "15 Rue de la Paix, 75002 Paris", None, datetime.now(), datetime.now()
            ))
            
            livreur2_id = str(uuid.uuid4())
            livreur2_password_hash = AuthService.hash_password("password123")
            users.append((
                livreur2_id, "livreur2@test.com", "Carlos Silva", "+33656789012",
                livreur2_password_hash, "livreur", "active", True, True,
                "30 Avenue de l'Opéra, 75002 Paris", None, datetime.now(), datetime.now()
            ))
            
            # Insert users
            user_insert_query = """
            INSERT INTO utilisateurs 
            (id, email, name, phone, password_hash, role, status, is_active, is_verified, 
             address, profile_image, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            for user in users:
                await cursor.execute(user_insert_query, user)
                print(f"   ✅ Created user: {user[1]}")
            
            print(f"✅ Created {len(users)} users")
            
            # Create restaurants
            print("\n🏪 Creating test restaurants...")
            restaurants = []
            
            restaurant1_id = str(uuid.uuid4())
            restaurants.append((
                restaurant1_id, resto1_owner_id, "Saveurs d'Afrique",
                "Restaurant africain authentique avec des spécialités du Sénégal, Côte d'Ivoire et Mali",
                '25 Rue de la Goutte d\'Or, 75018 Paris', "+33612345678", "contact@saveurs-afrique.com",
                "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800",
                '["Africain", "Sénégalais", "Halal"]', True, 4.5, 127, 3.00, 15.00, "30-45 min",
                '{"lundi": "12:00-15:00, 19:00-23:00", "mardi": "12:00-15:00, 19:00-23:00", "mercredi": "12:00-15:00, 19:00-23:00", "jeudi": "12:00-15:00, 19:00-23:00", "vendredi": "12:00-15:00, 19:00-23:00", "samedi": "12:00-23:00", "dimanche": "12:00-22:00"}',
                datetime.now(), datetime.now()
            ))
            
            restaurant2_id = str(uuid.uuid4())
            restaurants.append((
                restaurant2_id, resto2_owner_id, "Délices des Caraïbes",
                "Cuisine caribéenne traditionnelle: spécialités créoles, plats antillais et poulet boucané",
                '42 Boulevard de Belleville, 75020 Paris', "+33623456789", "contact@delices-caraibes.com",
                "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=800",
                '["Caribéen", "Créole", "Antillais"]', True, 4.7, 89, 2.50, 12.00, "25-40 min",
                '{"lundi": "11:30-15:00, 18:30-22:30", "mardi": "11:30-15:00, 18:30-22:30", "mercredi": "11:30-15:00, 18:30-22:30", "jeudi": "11:30-15:00, 18:30-22:30", "vendredi": "11:30-15:00, 18:30-23:00", "samedi": "12:00-23:00", "dimanche": "12:00-21:00"}',
                datetime.now(), datetime.now()
            ))
            
            restaurant3_id = str(uuid.uuid4())
            restaurants.append((
                restaurant3_id, resto1_owner_id, "Le Maquis",
                "Grillade africaine et poissons braisés dans une ambiance conviviale",
                '78 Rue du Faubourg Saint-Denis, 75010 Paris', "+33634567890", "contact@lemaquis.com",
                "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800",
                '["Africain", "Grillade", "Poisson"]', True, 4.3, 56, 3.50, 20.00, "35-50 min",
                '{"lundi": "12:00-14:30, 19:00-23:30", "mardi": "12:00-14:30, 19:00-23:30", "mercredi": "12:00-14:30, 19:00-23:30", "jeudi": "12:00-14:30, 19:00-23:30", "vendredi": "12:00-14:30, 19:00-00:00", "samedi": "12:00-00:00", "dimanche": "12:00-22:00"}',
                datetime.now(), datetime.now()
            ))
            
            # Insert restaurants
            restaurant_insert_query = """
            INSERT INTO restaurants 
            (id, owner_id, name, description, address, phone, email, image, 
             categories, is_open, rating, total_reviews, delivery_fee, min_order, 
             delivery_time, opening_hours, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            for restaurant in restaurants:
                await cursor.execute(restaurant_insert_query, restaurant)
                print(f"   ✅ Created restaurant: {restaurant[2]}")
            
            print(f"✅ Created {len(restaurants)} restaurants")
            
            # Create plats (dishes)
            print("\n🍽️  Creating test dishes...")
            plats = []
            
            # Restaurant 1 dishes (Saveurs d'Afrique)
            plats_resto1 = [
                ("Thiéboudienne", restaurant1_id, 14.50, "Plat principal"),
                ("Mafé Poulet", restaurant1_id, 13.00, "Plat principal"),
                ("Yassa Poulet", restaurant1_id, 12.50, "Plat principal"),
                ("Alloco", restaurant1_id, 6.50, "Entrée"),
                ("Pastels", restaurant1_id, 5.50, "Entrée")
            ]
            
            for plat_name, rest_id, price, category in plats_resto1:
                plat_id = str(uuid.uuid4())
                plats.append((
                    plat_id, rest_id, plat_name,
                    f"Description pour {plat_name}",
                    price, f"https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=400",
                    category, True, False, False, False,
                    '[]', 100, 20, datetime.now(), datetime.now()
                ))
                print(f"   ✅ Created dish: {plat_name}")
            
            # Restaurant 2 dishes (Délices des Caraïbes)
            plats_resto2 = [
                ("Colombo de Poulet", restaurant2_id, 13.50, "Plat principal"),
                ("Poulet Boucané", restaurant2_id, 14.00, "Plat principal"),
                ("Accras de Morue", restaurant2_id, 7.00, "Entrée"),
                ("Féroce d'Avocat", restaurant2_id, 8.50, "Entrée"),
                ("Flan Coco", restaurant2_id, 5.00, "Dessert")
            ]
            
            for plat_name, rest_id, price, category in plats_resto2:
                plat_id = str(uuid.uuid4())
                plats.append((
                    plat_id, rest_id, plat_name,
                    f"Description pour {plat_name}",
                    price, f"https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=400",
                    category, True, False, False, False,
                    '[]', 100, 20, datetime.now(), datetime.now()
                ))
                print(f"   ✅ Created dish: {plat_name}")
            
            # Restaurant 3 dishes (Le Maquis)
            plats_resto3 = [
                ("Poisson Braisé", restaurant3_id, 16.00, "Plat principal"),
                ("Brochettes de Bœuf", restaurant3_id, 12.00, "Plat principal"),
                ("Attiéké Poisson", restaurant3_id, 13.50, "Plat principal")
            ]
            
            for plat_name, rest_id, price, category in plats_resto3:
                plat_id = str(uuid.uuid4())
                plats.append((
                    plat_id, rest_id, plat_name,
                    f"Description pour {plat_name}",
                    price, f"https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=400",
                    category, True, False, False, False,
                    '[]', 100, 20, datetime.now(), datetime.now()
                ))
                print(f"   ✅ Created dish: {plat_name}")
            
            # Insert plats
            plat_insert_query = """
            INSERT INTO plats 
            (id, restaurant_id, name, description, price, image, category, 
             is_available, is_vegetarian, is_vegan, is_spicy, allergens, 
             popular_count, preparation_time, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            for plat in plats:
                await cursor.execute(plat_insert_query, plat)
            
            print(f"✅ Created {len(plats)} dishes")
            
            # Commit all changes
            await conn.commit()
            
            print("\n🎉 MySQL database seeding completed successfully!")
            print("\n📝 Test Accounts (all with password: 'password123'):")
            print("   👑 Admin:        admin@test.com")
            print("   👤 Client:       client@test.com") 
            print("   👨‍🍳 Restaurateur: resto1@test.com")
            print("   👩‍🍳 Restaurateur: resto2@test.com")
            print("   🚴 Livreur:      livreur1@test.com")
            print("   🚗 Livreur:      livreur2@test.com")
            print(f"\n📊 Summary:")
            print(f"   👥 Users: {len(users)}")
            print(f"   🏪 Restaurants: {len(restaurants)}")
            print(f"   🍽️  Dishes: {len(plats)}")
            
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        if conn:
            await conn.rollback()
        raise
    finally:
        if conn:
            conn.close()
            print("\n🔌 Database connection closed.")

if __name__ == "__main__":
    asyncio.run(seed_database())