INSERT INTO customers (id, name) VALUES
    ('acme', 'Acme'), ('birch', 'Birch')
ON CONFLICT (id) DO NOTHING;

INSERT INTO sites VALUES ('acme', 'Dallas'), ('acme', 'Austin'), ('birch', 'Dallas')
ON CONFLICT DO NOTHING;

INSERT INTO towers VALUES ('acme', 'Dallas', 'T-07'), ('acme', 'Austin', 'T-12'), ('birch', 'Dallas', 'T-07')
ON CONFLICT DO NOTHING;

INSERT INTO slots (customer_id, site, tower, slot) VALUES
    ('acme', 'Dallas', 'T-07', 3), ('acme', 'Dallas', 'T-07', 4),
    ('acme', 'Austin', 'T-12', 5),
    ('birch', 'Dallas', 'T-07', 3), ('birch', 'Dallas', 'T-07', 4)
ON CONFLICT (customer_id, site, tower, slot) DO NOTHING;

INSERT INTO gpus (serial, customer_id, slot_id, status)
SELECT serial, customer_id, slot_id, 'In service'
FROM (VALUES ('G-104', 'acme'), ('G-106', 'birch')) AS demo(serial, customer_id)
JOIN slots USING (customer_id)
WHERE site = 'Dallas' AND tower = 'T-07' AND slot = 3
  AND NOT EXISTS (SELECT 1 FROM gpus WHERE gpus.serial = demo.serial)
ON CONFLICT (serial) DO NOTHING;
