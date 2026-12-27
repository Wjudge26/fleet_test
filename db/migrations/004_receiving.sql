ALTER TABLE gpus
    DROP CONSTRAINT gpus_check,
    ADD CONSTRAINT gpu_status_placement
        CHECK ((status IN ('Removed', 'In transit', 'Received')) = (slot_id IS NULL));

CREATE TABLE work_orders (
    order_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    serial text NOT NULL,
    version integer NOT NULL,
    FOREIGN KEY (serial, version) REFERENCES gpu_events(serial, version),
    UNIQUE (serial, version),
    bench text NOT NULL CHECK (bench IN ('B-01', 'B-02', 'B-03')),
    closed_at timestamptz
);

CREATE UNIQUE INDEX one_open_order_per_gpu ON work_orders (serial) WHERE closed_at IS NULL;
