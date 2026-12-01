from dataclasses import dataclass
from typing import Any

@dataclass
class FieldChange:
    field_path: str
    operation: str
    old_value: Any = None
    new_value: Any = None

@dataclass
class AuditEvent:
    event_id: str
    sequence: int
    record_id: str
    actor: str
    timestamp: str
    changes: list[FieldChange]
    previous_hash: str
    event_hash: str

@dataclass(frozen=True)
class VerificationResult:
    valid: bool
    checked_events: int
    failed_index: int | None = None
    error_code: str | None = None
