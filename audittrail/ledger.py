import hashlib
import json
import uuid
from datetime import datetime, timezone
from dataclasses import asdict

from .diff import generate_diff
from .errors import AuditTrailError
from .models import AuditEvent, VerificationResult

GENESIS_HASH = "GENESIS"

class AuditLedger:
    """In-memory append-only audit ledger with a SHA-256 hash chain."""

    def __init__(self):
        self._events: list[AuditEvent] = []

    @property
    def events(self) -> tuple[AuditEvent, ...]:
        """Read-only collection view; event objects are exposed for inspection."""
        return tuple(self._events)

    @staticmethod
    def _canonical_json(payload: dict) -> bytes:
        return json.dumps(
            payload, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False
        ).encode("utf-8")

    @classmethod
    def _calculate_hash(cls, event: AuditEvent) -> str:
        payload = {
            "event_id": event.event_id,
            "sequence": event.sequence,
            "record_id": event.record_id,
            "actor": event.actor,
            "timestamp": event.timestamp,
            "changes": [asdict(change) for change in event.changes],
            "previous_hash": event.previous_hash,
        }
        return hashlib.sha256(cls._canonical_json(payload)).hexdigest()

    def record_change(
        self, record_id: str, actor: str,
        old_record: dict, new_record: dict
    ) -> AuditEvent:
        if not isinstance(record_id, str) or not record_id.strip():
            raise AuditTrailError("INVALID_RECORD_ID")
        if not isinstance(actor, str) or not actor.strip():
            raise AuditTrailError("INVALID_ACTOR")
        if not isinstance(old_record, dict) or not isinstance(new_record, dict):
            raise AuditTrailError("INVALID_RECORD")

        changes = generate_diff(old_record, new_record)
        if not changes:
            raise AuditTrailError("NO_CHANGES")

        # Validate that values can be represented in canonical JSON.
        try:
            self._canonical_json({
                "changes": [asdict(change) for change in changes]
            })
        except (TypeError, ValueError) as exc:
            raise AuditTrailError("INVALID_RECORD") from exc

        previous_hash = self._events[-1].event_hash if self._events else GENESIS_HASH
        event = AuditEvent(
            event_id=str(uuid.uuid4()),
            sequence=len(self._events) + 1,
            record_id=record_id,
            actor=actor,
            timestamp=datetime.now(timezone.utc).isoformat(),
            changes=changes,
            previous_hash=previous_hash,
            event_hash="",
        )
        event.event_hash = self._calculate_hash(event)
        self._events.append(event)
        return event

    def verify(self) -> VerificationResult:
        previous_hash = GENESIS_HASH
        for index, event in enumerate(self._events):
            expected_sequence = index + 1
            if event.sequence != expected_sequence:
                return VerificationResult(False, index, index, "SEQUENCE_MISMATCH")
            if event.previous_hash != previous_hash:
                return VerificationResult(False, index, index, "PREVIOUS_HASH_MISMATCH")
            if self._calculate_hash(event) != event.event_hash:
                return VerificationResult(False, index, index, "EVENT_HASH_MISMATCH")
            previous_hash = event.event_hash
        return VerificationResult(True, len(self._events))
