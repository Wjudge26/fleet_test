CREATE TABLE customers (
    id text PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE gpus (
    serial text PRIMARY KEY,
    customer_id text NOT NULL REFERENCES customers(id),
    site text NOT NULL,
    tower text NOT NULL,
    slot integer NOT NULL CHECK (slot > 0),
    status text NOT NULL,
    internal_note text NOT NULL DEFAULT '',
    UNIQUE (customer_id, site, tower, slot)
);
