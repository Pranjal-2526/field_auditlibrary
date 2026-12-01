from .models import FieldChange

def generate_diff(old_record: dict, new_record: dict) -> list[FieldChange]:
    """Generate a recursive field-level diff between two dictionaries.

    Nested dictionaries are traversed. Lists and scalar values are atomic.
    """
    changes: list[FieldChange] = []

    def compare(old, new, prefix=""):
        if isinstance(old, dict) and isinstance(new, dict):
            keys = sorted(set(old) | set(new), key=str)
            for key in keys:
                path = f"{prefix}.{key}" if prefix else str(key)
                if key not in old:
                    changes.append(FieldChange(path, "added", None, new[key]))
                elif key not in new:
                    changes.append(FieldChange(path, "removed", old[key], None))
                else:
                    compare(old[key], new[key], path)
        elif old != new:
            changes.append(FieldChange(prefix, "changed", old, new))

    compare(old_record, new_record)
    return changes
