CREATE TABLE sites (
    customer_id text REFERENCES customers(id),
    site text,
    PRIMARY KEY (customer_id, site)
);

CREATE TABLE towers (
    customer_id text,
    site text,
    tower text,
    PRIMARY KEY (customer_id, site, tower),
    FOREIGN KEY (customer_id, site) REFERENCES sites
);

CREATE TABLE slots (
    slot_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id text NOT NULL,
    site text NOT NULL,
    tower text NOT NULL,
    slot integer NOT NULL CHECK (slot > 0),
    FOREIGN KEY (customer_id, site, tower) REFERENCES towers,
    UNIQUE (customer_id, site, tower, slot),
    UNIQUE (customer_id, slot_id)
);

INSERT INTO sites SELECT DISTINCT customer_id, site FROM gpus;
INSERT INTO towers SELECT DISTINCT customer_id, site, tower FROM gpus;
INSERT INTO slots (customer_id, site, tower, slot)
SELECT customer_id, site, tower, slot FROM gpus;

ALTER TABLE gpus ADD COLUMN slot_id bigint UNIQUE;
UPDATE gpus AS g SET slot_id = s.slot_id
FROM slots AS s
WHERE (g.customer_id, g.site, g.tower, g.slot) = (s.customer_id, s.site, s.tower, s.slot);

-- Every installed GPU must match its original customer and position before dropping the old fields.
ALTER TABLE gpus
    ALTER COLUMN slot_id SET NOT NULL,
    ADD FOREIGN KEY (customer_id, slot_id) REFERENCES slots (customer_id, slot_id),
    DROP COLUMN site, DROP COLUMN tower, DROP COLUMN slot;

CREATE VIEW gpu_inventory AS
SELECT serial, customer_id, site, tower, slot, status, internal_note
FROM gpus JOIN slots USING (customer_id, slot_id);
