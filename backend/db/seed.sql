-- Catégorie
INSERT INTO categories(name) VALUES ('Grillades')
ON CONFLICT(name) DO NOTHING;

-- Restaurant
INSERT INTO restaurants(name, address) VALUES ('Chez Koffi', 'Yopougon')
ON CONFLICT DO NOTHING;

-- Deux plats
WITH c AS (SELECT id FROM categories WHERE name='Grillades'),
     r AS (SELECT id FROM restaurants WHERE name='Chez Koffi')
INSERT INTO plats(name, description, price, popular, category_id, restaurant_id)
SELECT 'Poulet braisé', 'Avec attiéké', 3500, TRUE, c.id, r.id FROM c, r
ON CONFLICT DO NOTHING;

WITH c AS (SELECT id FROM categories WHERE name='Grillades'),
     r AS (SELECT id FROM restaurants WHERE name='Chez Koffi')
INSERT INTO plats(name, description, price, popular, category_id, restaurant_id)
SELECT 'Poisson braisé', 'Tilapia', 4000, FALSE, c.id, r.id FROM c, r
ON CONFLICT DO NOTHING;
