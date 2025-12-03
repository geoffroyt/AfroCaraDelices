-- =============================================
-- SCHÉMA MYSQL POUR DÉLICES AFRO-CARAÏBE
-- =============================================

-- Créer la base de données si elle n'existe pas
CREATE DATABASE IF NOT EXISTS delivery_bd CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE delivery_bd;

-- =============================================
-- TABLE: utilisateurs
-- =============================================
CREATE TABLE IF NOT EXISTS utilisateurs (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('client', 'restaurateur', 'livreur', 'admin') NOT NULL DEFAULT 'client',
    status ENUM('pending', 'active', 'client_active', 'rejected', 'suspended', 'documents_pending') NOT NULL DEFAULT 'pending',
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    oauth_provider VARCHAR(50) DEFAULT NULL,
    oauth_id VARCHAR(255) DEFAULT NULL,
    address TEXT DEFAULT NULL,
    profile_image VARCHAR(500) DEFAULT NULL,
    approval_deadline DATETIME DEFAULT NULL,
    rejection_reason TEXT DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- TABLE: restaurants
-- =============================================
CREATE TABLE IF NOT EXISTS restaurants (
    id VARCHAR(36) PRIMARY KEY,
    owner_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    address TEXT NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(255),
    image VARCHAR(500),
    categories JSON DEFAULT NULL,  -- Array de catégories
    is_open BOOLEAN DEFAULT TRUE,
    rating DECIMAL(2,1) DEFAULT 0.0,
    total_reviews INT DEFAULT 0,
    delivery_fee DECIMAL(10,2) DEFAULT 2.50,
    min_order DECIMAL(10,2) DEFAULT 10.00,
    delivery_time VARCHAR(50) DEFAULT '30-45 min',
    opening_hours JSON DEFAULT NULL,  -- Horaires d'ouverture
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES utilisateurs(id) ON DELETE CASCADE,
    INDEX idx_owner (owner_id),
    INDEX idx_rating (rating),
    INDEX idx_is_open (is_open),
    FULLTEXT INDEX idx_search (name, description)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- TABLE: plats
-- =============================================
CREATE TABLE IF NOT EXISTS plats (
    id VARCHAR(36) PRIMARY KEY,
    restaurant_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    image VARCHAR(500),
    category VARCHAR(100),
    is_available BOOLEAN DEFAULT TRUE,
    is_vegetarian BOOLEAN DEFAULT FALSE,
    is_vegan BOOLEAN DEFAULT FALSE,
    is_spicy BOOLEAN DEFAULT FALSE,
    allergens JSON DEFAULT NULL,  -- Array d'allergènes
    popular_count INT DEFAULT 0,
    preparation_time INT DEFAULT 20,  -- en minutes
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE,
    INDEX idx_restaurant (restaurant_id),
    INDEX idx_category (category),
    INDEX idx_available (is_available),
    INDEX idx_popular (popular_count),
    FULLTEXT INDEX idx_search (name, description)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- TABLE: commandes
-- =============================================
CREATE TABLE IF NOT EXISTS commandes (
    id VARCHAR(36) PRIMARY KEY,
    client_id VARCHAR(36) NOT NULL,
    restaurant_id VARCHAR(36) NOT NULL,
    livreur_id VARCHAR(36) DEFAULT NULL,
    status ENUM('pending', 'confirmed', 'preparing', 'ready', 'in_delivery', 'delivered', 'cancelled') NOT NULL DEFAULT 'pending',
    items JSON NOT NULL,  -- Array d'items [{plat_id, name, quantity, price}]
    subtotal DECIMAL(10,2) NOT NULL,
    delivery_fee DECIMAL(10,2) NOT NULL,
    tax DECIMAL(10,2) DEFAULT 0.00,
    total DECIMAL(10,2) NOT NULL,
    delivery_address TEXT NOT NULL,
    delivery_instructions TEXT DEFAULT NULL,
    payment_method VARCHAR(50) NOT NULL,
    payment_status ENUM('pending', 'paid', 'failed', 'refunded') DEFAULT 'pending',
    payment_intent_id VARCHAR(255) DEFAULT NULL,
    estimated_delivery_time DATETIME DEFAULT NULL,
    delivered_at DATETIME DEFAULT NULL,
    cancelled_at DATETIME DEFAULT NULL,
    cancellation_reason TEXT DEFAULT NULL,
    rating INT DEFAULT NULL,
    review TEXT DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES utilisateurs(id) ON DELETE CASCADE,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE,
    FOREIGN KEY (livreur_id) REFERENCES utilisateurs(id) ON DELETE SET NULL,
    INDEX idx_client (client_id),
    INDEX idx_restaurant (restaurant_id),
    INDEX idx_livreur (livreur_id),
    INDEX idx_status (status),
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- TABLE: livraisons
-- =============================================
CREATE TABLE IF NOT EXISTS livraisons (
    id VARCHAR(36) PRIMARY KEY,
    commande_id VARCHAR(36) NOT NULL UNIQUE,
    livreur_id VARCHAR(36) NOT NULL,
    status ENUM('assigned', 'picked_up', 'in_transit', 'delivered', 'failed') NOT NULL DEFAULT 'assigned',
    pickup_time DATETIME DEFAULT NULL,
    delivery_time DATETIME DEFAULT NULL,
    location_lat DECIMAL(10,8) DEFAULT NULL,
    location_lng DECIMAL(11,8) DEFAULT NULL,
    distance_km DECIMAL(10,2) DEFAULT NULL,
    notes TEXT DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (commande_id) REFERENCES commandes(id) ON DELETE CASCADE,
    FOREIGN KEY (livreur_id) REFERENCES utilisateurs(id) ON DELETE CASCADE,
    INDEX idx_commande (commande_id),
    INDEX idx_livreur (livreur_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- TABLE: documents (pour restaurateurs et livreurs)
-- =============================================
CREATE TABLE IF NOT EXISTS documents (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    document_type ENUM('id_card', 'business_license', 'insurance', 'vehicle_registration', 'driver_license', 'other') NOT NULL,
    file_url VARCHAR(500) NOT NULL,
    status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
    rejection_reason TEXT DEFAULT NULL,
    uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    reviewed_at DATETIME DEFAULT NULL,
    reviewed_by VARCHAR(36) DEFAULT NULL,
    FOREIGN KEY (user_id) REFERENCES utilisateurs(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewed_by) REFERENCES utilisateurs(id) ON DELETE SET NULL,
    INDEX idx_user (user_id),
    INDEX idx_status (status),
    INDEX idx_type (document_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- TABLE: notifications
-- =============================================
CREATE TABLE IF NOT EXISTS notifications (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    type VARCHAR(50) NOT NULL,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    data JSON DEFAULT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES utilisateurs(id) ON DELETE CASCADE,
    INDEX idx_user (user_id),
    INDEX idx_read (is_read),
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- TABLE: analytics (pour les statistiques)
-- =============================================
CREATE TABLE IF NOT EXISTS analytics (
    id VARCHAR(36) PRIMARY KEY,
    entity_type ENUM('restaurant', 'livreur', 'platform') NOT NULL,
    entity_id VARCHAR(36) DEFAULT NULL,
    metric_type VARCHAR(50) NOT NULL,
    metric_value DECIMAL(15,2) NOT NULL,
    date DATE NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_entity (entity_type, entity_id),
    INDEX idx_date (date),
    INDEX idx_metric (metric_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- VUES UTILES
-- =============================================

-- Vue pour les commandes avec détails
CREATE OR REPLACE VIEW v_commandes_details AS
SELECT 
    c.*,
    u.name as client_name,
    u.phone as client_phone,
    r.name as restaurant_name,
    r.phone as restaurant_phone,
    l.name as livreur_name,
    l.phone as livreur_phone
FROM commandes c
LEFT JOIN utilisateurs u ON c.client_id = u.id
LEFT JOIN restaurants r ON c.restaurant_id = r.id
LEFT JOIN utilisateurs l ON c.livreur_id = l.id;

-- Vue pour les restaurants avec statistiques
CREATE OR REPLACE VIEW v_restaurants_stats AS
SELECT 
    r.*,
    u.name as owner_name,
    u.email as owner_email,
    COUNT(DISTINCT c.id) as total_commandes,
    COALESCE(SUM(c.total), 0) as total_revenue,
    COALESCE(AVG(c.rating), 0) as avg_rating
FROM restaurants r
LEFT JOIN utilisateurs u ON r.owner_id = u.id
LEFT JOIN commandes c ON r.id = c.restaurant_id
GROUP BY r.id;

-- =============================================
-- DONNÉES DE TEST (OPTIONNEL)
-- =============================================

-- Insérer un utilisateur admin par défaut
INSERT INTO utilisateurs (id, email, name, phone, password_hash, role, status, is_active, is_verified)
VALUES (
    UUID(),
    'admin@delicesafrocaraibe.com',
    'Administrateur',
    '+33612345678',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIxF6k4J3O',  -- password: admin123
    'admin',
    'active',
    TRUE,
    TRUE
)
ON DUPLICATE KEY UPDATE email=email;

-- =============================================
-- FIN DU SCHÉMA
-- =============================================
