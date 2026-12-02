from audittrail.verifier import verify_audit_chain

result = verify_audit_chain()

print("\nAUDIT VERIFICATION RESULT")
print("-------------------------")
print("Valid:", result["valid"])
print("Events checked:", result["checked_events"])
print("Failed sequence:", result["failed_sequence"])
print("Reason:", result["reason"])