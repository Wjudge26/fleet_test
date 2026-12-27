ALTER TABLE gpus
    ADD COLUMN custodian text NOT NULL DEFAULT 'Site technician',
    ADD COLUMN destination text,
    ALTER COLUMN slot_id DROP NOT NULL,
    ADD CHECK ((status IN ('Removed', 'In transit')) = (slot_id IS NULL)),
    ADD CHECK ((slot_id IS NULL) = (destination IS NOT NULL));

ALTER TABLE gpu_events
    ADD COLUMN status text NOT NULL DEFAULT 'Flagged',
    ADD COLUMN custodian text NOT NULL DEFAULT 'Site technician',
    ADD COLUMN destination text;

CREATE OR REPLACE VIEW gpu_inventory AS
SELECT serial, customer_id, site, tower, slot, status, internal_note
FROM gpus LEFT JOIN slots USING (customer_id, slot_id);
