-- Vytvoreni tabulky products pro PostgreSQL databazi
-- Pouzij v n8n PostgreSQL credential s databazi n8n_sklad.

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    price NUMERIC(12,2) NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0
);

INSERT INTO products (name, price, quantity) VALUES
    ('Notebook Lenovo ThinkPad', 25990.00, 5),
    ('Myš Logitech MX Master 3', 2490.00, 12),
    ('Monitor Dell 27"', 6990.00, 3),
    ('Klavesnice Keychron K2', 2290.00, 8),
    ('USB-C hub 7v1', 990.00, 20)
ON CONFLICT (name) DO NOTHING;
