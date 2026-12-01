# Field Audit Library

A reusable Python library for tracking field-level record changes and detecting tampering in audit history. Example domain: a direct-to-consumer ethnic-wear business managing products, orders, customers, and inventory.

## Features

- Field-level diffs for added, removed, and changed fields.
- Recursive comparison of nested dictionaries.
- SHA-256 hash chain linking every event to its predecessor.
- Verification of event hashes, links, and sequence order.
- English, Hindi, and Gujarati message catalogues.
- No runtime dependencies; `pytest` is used for development tests.

## Design note

### Data model

Each `AuditEvent` contains a unique event ID, record ID, actor, UTC timestamp, a list of field changes, sequence number, previous hash, and its own hash. A `FieldChange` contains a field path, operation (`added`, `removed`, or `changed`), old value, and new value.

### Algorithms

1. **Diff generation:** recursively compare dictionaries. A missing key is an addition or removal; a present key with a different value is a change. Lists and scalar values are treated as atomic values to avoid unstable list-index paths.
2. **Hash generation:** serialize the event payload as canonical JSON (`sort_keys=True`, compact separators, UTF-8, Unicode preserved), then calculate SHA-256. The payload includes the sequence number and previous hash.
3. **Verification:** check sequence order, expected previous-hash link, and recomputed event hash for every event.

### Edge cases and decisions

- Identical records produce no event and raise `NO_CHANGES`.
- Added and removed keys are represented explicitly.
- Nested dictionaries use dotted paths (for example, `pricing.sale_price`).
- Lists are compared as whole values; element-level list diffing is intentionally not attempted because reordering can make index-based diffs misleading.
- Empty histories verify successfully.
- Invalid record IDs and actors are rejected.
- Unicode is preserved in values; user-facing error messages are looked up by locale.
- Events are held in memory in this reference implementation. A production integration should persist them in append-only storage and restrict write access.

**Security limitation:** a plain hash chain detects edits, deletions, and reordering when the trusted chain head is retained. An attacker who can rewrite the entire history and replace the trusted head can recompute the chain. For stronger guarantees, periodically anchor the latest hash in a separate protected system, sign events, or use write-once storage.

## Project structure

```text
field_audit_library/
├── audittrail/
│   ├── __init__.py
│   ├── diff.py
│   ├── errors.py
│   ├── i18n.py
│   ├── models.py
│   └── ledger.py
├── examples/
│   └── product_integration.py
├── tests/
│   ├── test_diff.py
│   └── test_ledger.py
├── pyproject.toml
└── README.md
```

## Setup

Python 3.12 or newer is recommended.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

If PowerShell blocks activation, run the commands below using `\.venv\Scripts\python.exe` instead.

## Run tests

```powershell
python -m pytest
```

## Run the integration example

```powershell
python examples/product_integration.py
```

## Example usage

```python
from audittrail import AuditLedger

ledger = AuditLedger()
before = {"name": "Bandhani Saree", "price": 2500, "stock": 20}
after = {"name": "Bandhani Saree", "price": 2800, "stock": 17}

event = ledger.record_change(
    record_id="product-101",
    actor="inventory.manager",
    old_record=before,
    new_record=after,
)

print(event.changes)
print(ledger.verify().valid)  # True
```

## Localisation

The library returns stable error codes rather than embedding user-facing text in its core logic. Use `message_for(code, locale)` to obtain a translated message. Supported locales: `en`, `hi`, and `gu`. Unknown locales fall back to English.

## GitHub submission checklist

1. Create a public GitHub repository named `field-audit-library`.
2. Upload the project files (do not upload `.venv` or `__pycache__`).
3. Run `python -m pytest` in the VS Code terminal.
4. Capture a screenshot showing the command and all passing tests.
5. Add the screenshot to the repository, for example `docs/test-report.png`.
6. Submit the GitHub repository URL, README, and screenshot.


## Visual dashboard (recommended demo)

The project also includes a Streamlit dashboard designed for non-technical reviewers. It presents product changes in plain language, shows before/after values, identifies the person who made the change, and displays the hash-chain verification status. The sidebar supports English, Hindi, and Gujarati.

Install the optional UI dependencies:

```powershell
pip install -e ".[ui,dev]"
```

Launch the dashboard:

```powershell
streamlit run app.py
```

To demonstrate tamper detection, turn on **Demonstrate tampering** in the sidebar. The dashboard deliberately alters an audit value and the integrity panel changes to a tampering warning. Turn it off to restore the valid demonstration.
