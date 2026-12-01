from audittrail import generate_diff

def test_detects_added_removed_and_changed_fields():
    changes = generate_diff(
        {"name": "Saree", "price": 100, "stock": 5},
        {"name": "Saree", "price": 120, "color": "Red"},
    )
    actual = {(c.field_path, c.operation, c.old_value, c.new_value) for c in changes}
    assert actual == {
        ("price", "changed", 100, 120),
        ("stock", "removed", 5, None),
        ("color", "added", None, "Red"),
    }

def test_nested_dictionary_diff():
    changes = generate_diff(
        {"inventory": {"available": 10, "reserved": 2}},
        {"inventory": {"available": 8, "reserved": 2}},
    )
    assert len(changes) == 1
    assert changes[0].field_path == "inventory.available"
    assert changes[0].operation == "changed"

def test_identical_records_have_empty_diff():
    assert generate_diff({"price": 100}, {"price": 100}) == []

def test_lists_are_compared_as_whole_values():
    changes = generate_diff({"sizes": ["S", "M"]}, {"sizes": ["S", "M", "L"]})
    assert len(changes) == 1
    assert changes[0].field_path == "sizes"
