
import json
from datetime import datetime
from decimal import Decimal

from database import get_connection

from .processor import calculate_event_hash, normalize_value

GENESIS_HASH = "GENESIS"


def decode_json_value(value):
    """Decode a MySQL JSON value into a Python value."""

    if value is None:
        return None

    if isinstance(value, (str, bytes, bytearray)):
        return json.loads(value)

    return value


def verify_audit_chain():
    """
    Verify event sequence, previous hashes,
    event hashes, and the stored chain head.
    """

    connection = get_connection()

    if connection is None:
        raise RuntimeError("DATABASE_CONNECTION_FAILED")

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM audit_events
            ORDER BY sequence_no ASC
        """)

        events = cursor.fetchall()

        cursor.execute("""
            SELECT last_sequence, last_hash
            FROM audit_chain_state
            WHERE id = 1
        """)

        state = cursor.fetchone()

        if state is None:
            raise RuntimeError("AUDIT_CHAIN_STATE_MISSING")

        previous_hash = GENESIS_HASH
        expected_sequence = 1

        for event in events:

            sequence = event["sequence_no"]

            if sequence != expected_sequence:
                return {
                    "valid": False,
                    "checked_events": expected_sequence - 1,
                    "failed_sequence": sequence,
                    "reason": "SEQUENCE_MISMATCH",
                }

            if event["previous_hash"] != previous_hash:
                return {
                    "valid": False,
                    "checked_events": expected_sequence - 1,
                    "failed_sequence": sequence,
                    "reason": "PREVIOUS_HASH_MISMATCH",
                }

            cursor.execute("""
                SELECT field_path, operation, old_value, new_value
                FROM audit_event_changes
                WHERE event_id = %s
                ORDER BY change_id ASC
            """, (event["event_id"],))

            rows = cursor.fetchall()

            changes = []

            for row in rows:
                changes.append({
                    "field_path": row["field_path"],
                    "operation": row["operation"],
                    "old_value": normalize_value(
                        decode_json_value(row["old_value"])
                    ),
                    "new_value": normalize_value(
                        decode_json_value(row["new_value"])
                    ),
                })

            timestamp = event["created_at"]

            if isinstance(timestamp, datetime):
                timestamp = timestamp.isoformat()
            else:
                timestamp = str(timestamp)

            payload = {
                "event_id": str(event["event_uuid"]),
                "sequence": sequence,
                "table_name": event["table_name"],
                "record_id": event["record_id"],
                "operation": event["operation"],
                "actor": event["actor"],
                "timestamp": timestamp,
                "changes": changes,
                "previous_hash": event["previous_hash"],
            }

            calculated_hash = calculate_event_hash(payload)

            if calculated_hash != event["event_hash"]:
                return {
                    "valid": False,
                    "checked_events": expected_sequence - 1,
                    "failed_sequence": sequence,
                    "reason": "EVENT_HASH_MISMATCH",
                }

            previous_hash = calculated_hash
            expected_sequence += 1

        # Check whether the stored chain head matches
        # the final verified event.
        if state["last_sequence"] != len(events):
            return {
                "valid": False,
                "checked_events": len(events),
                "failed_sequence": None,
                "reason": "CHAIN_STATE_SEQUENCE_MISMATCH",
            }

        if state["last_hash"] != previous_hash:
            return {
                "valid": False,
                "checked_events": len(events),
                "failed_sequence": None,
                "reason": "CHAIN_HEAD_HASH_MISMATCH",
            }

        return {
            "valid": True,
            "checked_events": len(events),
            "failed_sequence": None,
            "reason": "AUDIT_CHAIN_VALID",
        }

    finally:
        connection.close()
