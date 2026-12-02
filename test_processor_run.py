from audittrail.processor import process_pending_events

count = process_pending_events()

print("Processed events:", count)