def is_empty(value):
    """Return True only for None or an empty string (not 0 or False)."""
    return value is None or value == ""


def safe_property_updates(existing, proposed):
    """Return the proposed values that fill empty properties in existing."""
    if not isinstance(existing, dict) or not isinstance(proposed, dict):
        raise ValueError("existing and proposed must both be dictionaries")

    updates = {}
    for key, new_value in proposed.items():
        if key in existing and is_empty(existing[key]) and not is_empty(new_value):
            updates[key] = new_value
    return updates