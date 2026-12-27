ALTER TABLE gpus
    DROP CONSTRAINT gpu_status_placement,
    ADD CONSTRAINT gpu_status_placement
        CHECK ((status IN ('Removed', 'In transit', 'Received', 'Returning')) = (slot_id IS NULL));

-- Both QA actions share a request key even though their evidence lives in different tables.
CREATE TABLE release_requests (request_id uuid PRIMARY KEY);

CREATE TABLE release_approvals (
    order_id bigint NOT NULL,
    attempt integer NOT NULL,
    PRIMARY KEY (order_id, attempt),
    FOREIGN KEY (order_id, attempt) REFERENCES test_runs(order_id, attempt),
    version integer NOT NULL CHECK (version > 0),
    summary text NOT NULL CHECK (length(trim(summary)) > 0),
    approved_by text NOT NULL CHECK (approved_by = 'qa_lead'),
    approved_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    request_id uuid NOT NULL UNIQUE REFERENCES release_requests(request_id),
    release_version integer CHECK (release_version > 0)
);

CREATE UNIQUE INDEX one_dispatch_per_order ON release_approvals (order_id)
    WHERE release_version IS NOT NULL;

CREATE VIEW return_shipments AS
SELECT w.serial, a.release_version AS version, a.order_id, a.summary, a.approved_by, a.approved_at, a.attempt
FROM release_approvals a JOIN work_orders w USING (order_id)
WHERE a.release_version IS NOT NULL;
