
import hashlib
import json
import uuid

from dataclasses import asdict
from datetime import datetime, timezone
from decimal import Decimal

from database import get_connection

from .diff import generate_diff
from .repository import (
    get_pending_events,
    mark_event_processed,
    save_audit_event,
)

GENESIS_HASH = "GENESIS"


def normalize_value(value):
    """Convert database values into JSON-compatible values."""

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, datetime):
        return value.isoformat()

    if isinstance(value, dict):
        return {
            key: normalize_value(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [normalize_value(item) for item in value]

    return value


def parse_json(value):
    """Parse JSON returned by MySQL."""

    if value is None:
        return {}

    if isinstance(value, str):
        value = json.loads(value)

    return normalize_value(value)


def canonical_json(payload):
    """Generate consistent JSON bytes for hashing."""

    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def calculate_event_hash(payload):
    return hashlib.sha256(canonical_json(payload)).hexdigest()


def process_pending_events():
    """
    Process pending MySQL outbox entries and save
    permanent hash-chained audit events.
    """

    connection = get_connection()

    if connection is None:
        raise RuntimeError("DATABASE_CONNECTION_FAILED")

    processed_count = 0

    try:
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        # Lock the chain state so concurrent processors
        # cannot create conflicting sequence numbers.
        cursor.execute("""
            SELECT last_sequence, last_hash
            FROM audit_chain_state
            WHERE id = 1
            FOR UPDATE
        """)

        state = cursor.fetchone()

        if state is None:
            raise RuntimeError("AUDIT_CHAIN_STATE_MISSING")

        sequence = state["last_sequence"]
        previous_hash = state["last_hash"]

        pending_events = get_pending_events(cursor)

        for item in pending_events:

            old_record = parse_json(item["old_data"])
            new_record = parse_json(item["new_data"])

            changes = generate_diff(old_record, new_record)

            # Skip events that contain no actual field changes.
            if not changes:
                mark_event_processed(cursor, item["id"])
                continue

            changes = [
                type(change)(
                    field_path=change.field_path,
                    operation=change.operation,
                    old_value=normalize_value(change.old_value),
                    new_value=normalize_value(change.new_value),
                )
                for change in changes
            ]

            sequence += 1

            event_id = str(uuid.uuid4())

            created_at = item["created_at"]

            if isinstance(created_at, datetime):
                timestamp = created_at.isoformat()
            else:
                timestamp = str(created_at)

            change_data = [
                asdict(change) for change in changes
            ]

            payload = {
                "event_id": event_id,
                "sequence": sequence,
                "table_name": item["table_name"],
                "record_id": item["record_id"],
                "operation": item["operation"],
                "actor": item["actor"],
                "timestamp": timestamp,
                "changes": change_data,
                "previous_hash": previous_hash,
            }

            event_hash = calculate_event_hash(payload)

            save_audit_event(
                cursor=cursor,
                sequence_no=sequence,
                event_uuid=event_id,
                table_name=item["table_name"],
                record_id=item["record_id"],
                operation=item["operation"],
                actor=item["actor"],
                created_at=created_at,
                previous_hash=previous_hash,
                event_hash=event_hash,
                changes=changes,
            )

            previous_hash = event_hash

            cursor.execute("""
                UPDATE audit_chain_state
                SET last_sequence = %s,
                    last_hash = %s
                WHERE id = 1
            """, (sequence, previous_hash))

            mark_event_processed(cursor, item["id"])

            processed_count += 1

        connection.commit()

        cursor.close()

        return processed_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
