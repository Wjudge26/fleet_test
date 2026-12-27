ALTER TABLE gpus ADD COLUMN version integer NOT NULL DEFAULT 0;

CREATE TABLE gpu_events (
    serial text REFERENCES gpus(serial),
    version integer CHECK (version > 0),
    PRIMARY KEY (serial, version),
    occurred_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    actor text NOT NULL,
    request_id uuid NOT NULL,
    UNIQUE (actor, request_id),
    action text NOT NULL,
    symptom text,
    source_slot_id bigint NOT NULL REFERENCES slots(slot_id),
    site text NOT NULL,
    tower text NOT NULL,
    slot integer NOT NULL,
    milestone text
);
