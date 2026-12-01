import pytest
from audittrail import AuditLedger, AuditTrailError, message_for

def add_event(ledger, old=100, new=120):
    return ledger.record_change("product-1", "manager", {"price": old}, {"price": new})

def test_records_event_and_verifies_chain():
    ledger = AuditLedger()
    event = add_event(ledger)
    assert event.sequence == 1
    assert event.previous_hash == "GENESIS"
    assert len(event.event_hash) == 64
    assert ledger.verify().valid

def test_links_multiple_events():
    ledger = AuditLedger()
    first = add_event(ledger, 100, 120)
    second = add_event(ledger, 120, 150)
    assert second.previous_hash == first.event_hash
    assert ledger.verify().valid

def test_empty_history_is_valid():
    result = AuditLedger().verify()
    assert result.valid and result.checked_events == 0

def test_identical_records_are_rejected():
    ledger = AuditLedger()
    with pytest.raises(AuditTrailError) as error:
        ledger.record_change("p1", "manager", {"price": 10}, {"price": 10})
    assert error.value.code == "NO_CHANGES"

@pytest.mark.parametrize("record_id,actor,old,new,code", [
    ("", "manager", {}, {"x": 1}, "INVALID_RECORD_ID"),
    ("p1", "", {}, {"x": 1}, "INVALID_ACTOR"),
    ("p1", "manager", [], {"x": 1}, "INVALID_RECORD"),
])
def test_invalid_inputs(record_id, actor, old, new, code):
    with pytest.raises(AuditTrailError) as error:
        AuditLedger().record_change(record_id, actor, old, new)
    assert error.value.code == code

def test_detects_modified_event():
    ledger = AuditLedger()
    event = add_event(ledger)
    event.changes[0].new_value = 999
    result = ledger.verify()
    assert not result.valid
    assert result.error_code == "EVENT_HASH_MISMATCH"

def test_detects_deleted_event_in_middle():
    ledger = AuditLedger()
    add_event(ledger, 100, 120)
    add_event(ledger, 120, 150)
    add_event(ledger, 150, 180)
    del ledger._events[1]
    result = ledger.verify()
    assert not result.valid

def test_detects_reordered_events():
    ledger = AuditLedger()
    add_event(ledger, 100, 120)
    add_event(ledger, 120, 150)
    ledger._events.reverse()
    assert not ledger.verify().valid

def test_localised_messages_and_fallback():
    assert message_for("CHAIN_VALID", "en") == "Audit history is valid."
    assert "ऑडिट" in message_for("CHAIN_VALID", "hi")
    assert "ઓડિટ" in message_for("CHAIN_VALID", "gu")
    assert message_for("CHAIN_VALID", "fr") == message_for("CHAIN_VALID", "en")
