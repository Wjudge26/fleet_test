CREATE TABLE repairs (
    order_id bigint REFERENCES work_orders(order_id),
    revision integer CHECK (revision > 0),
    PRIMARY KEY (order_id, revision),
    diagnosis text NOT NULL CHECK (length(trim(diagnosis)) BETWEEN 1 AND 500),
    work_done text NOT NULL CHECK (length(trim(work_done)) BETWEEN 1 AND 500),
    technician text NOT NULL,
    occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    request_id uuid NOT NULL UNIQUE
);

CREATE TABLE test_runs (
    order_id bigint REFERENCES work_orders(order_id),
    attempt integer CHECK (attempt > 0),
    PRIMARY KEY (order_id, attempt),
    revision integer NOT NULL CHECK (revision >= 0),
    test_type text NOT NULL DEFAULT 'cooling' CHECK (test_type = 'cooling'),
    temperature_c double precision NOT NULL CHECK (temperature_c > '-Infinity' AND temperature_c < 'Infinity'),
    passed boolean GENERATED ALWAYS AS (temperature_c <= 80) STORED,
    technician text NOT NULL,
    occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    request_id uuid NOT NULL UNIQUE
);

CREATE VIEW work_order_history AS
SELECT order_id, revision, occurred_at, technician, request_id, diagnosis, work_done,
       NULL::integer AS attempt, NULL::text AS test_type, NULL::double precision AS temperature_c,
       NULL::boolean AS passed
FROM repairs
UNION ALL
SELECT order_id, revision, occurred_at, technician, request_id, NULL, NULL,
       attempt, test_type, temperature_c, passed
FROM test_runs;
