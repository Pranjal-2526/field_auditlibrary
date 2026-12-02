
import json


def get_pending_events(cursor):
    """Fetch database changes that have not yet been processed."""

    cursor.execute("""
        SELECT *
        FROM audit_outbox
        WHERE processed_at IS NULL
        ORDER BY id ASC
        FOR UPDATE
    """)

    return cursor.fetchall()


def mark_event_processed(cursor, outbox_id):
    """Mark an outbox event as successfully processed."""

    cursor.execute("""
        UPDATE audit_outbox
        SET processed_at = CURRENT_TIMESTAMP(6)
        WHERE id = %s
          AND processed_at IS NULL
    """, (outbox_id,))


def save_audit_event(
    cursor,
    sequence_no,
    event_uuid,
    table_name,
    record_id,
    operation,
    actor,
    created_at,
    previous_hash,
    event_hash,
    changes,
):
    """Save an audit event and all its field-level changes."""

    cursor.execute("""
        INSERT INTO audit_events (
            sequence_no,
            event_uuid,
            table_name,
            record_id,
            operation,
            actor,
            created_at,
            previous_hash,
            event_hash
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        sequence_no,
        event_uuid,
        table_name,
        record_id,
        operation,
        actor,
        created_at,
        previous_hash,
        event_hash,
    ))

    event_id = cursor.lastrowid

    for change in changes:
        old_value = (
            json.dumps(change.old_value, ensure_ascii=False)
            if change.old_value is not None else None
        )

        new_value = (
            json.dumps(change.new_value, ensure_ascii=False)
            if change.new_value is not None else None
        )

        cursor.execute("""
            INSERT INTO audit_event_changes (
                event_id,
                field_path,
                operation,
                old_value,
                new_value
            )
            VALUES (%s, %s, %s, %s, %s)
        """, (
            event_id,
            change.field_path,
            change.operation,
            old_value,
            new_value,
        ))

    return event_id
