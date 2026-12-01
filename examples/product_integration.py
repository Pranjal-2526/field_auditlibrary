from audittrail import AuditLedger, message_for

ledger = AuditLedger()

product_before = {
    "sku": "SAR-101",
    "name": "Bandhani Saree",
    "price": 2500,
    "inventory": {"available": 20, "reserved": 2},
    "description": "હાથથી બનાવેલી બાંધણી સાડી",
}
product_after = {
    "sku": "SAR-101",
    "name": "Bandhani Saree",
    "price": 2800,
    "inventory": {"available": 17, "reserved": 2},
    "description": "હાથથી બનાવેલી બાંધણી સાડી",
    "occasion": "Festive",
}

event = ledger.record_change(
    record_id="product-SAR-101",
    actor="inventory.manager",
    old_record=product_before,
    new_record=product_after,
)

print("Recorded changes:")
for change in event.changes:
    print(change.field_path, change.operation, change.old_value, "->", change.new_value)

result = ledger.verify()
status_code = "CHAIN_VALID" if result.valid else "CHAIN_INVALID"
print(message_for(status_code, "en"))
print(message_for(status_code, "hi"))
print(message_for(status_code, "gu"))
