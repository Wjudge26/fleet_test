INSERT INTO customers (id, name) VALUES
    ('acme', 'Acme'), ('birch', 'Birch')
ON CONFLICT (id) DO NOTHING;

INSERT INTO gpus (serial, customer_id, site, tower, slot, status) VALUES
    ('G-104', 'acme', 'Dallas', 'T-07', 3, 'In service'),
    ('G-106', 'birch', 'Dallas', 'T-07', 3, 'In service')
ON CONFLICT (serial) DO NOTHING;
