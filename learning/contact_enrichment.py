PLACEHOLDER_VALUES = {"n/a", "na", "unknown", "tbd", "none", "null", "-"}


def normalise_email(email):
    """Return a cleaned, lowercase email, or None if it's missing or a placeholder."""
    if not isinstance(email, str):
        return None

    cleaned = email.strip().lower()

    if not cleaned or cleaned in PLACEHOLDER_VALUES:
        return None

    return cleaned

def is_valid_email(email):
    """Basic format check. Not full RFC compliance or mailbox verification."""
    cleaned = normalise_email(email)
    if cleaned is None:
        return False

    if any(char.isspace() for char in cleaned):
        return False

    if cleaned.count("@") != 1:
        return False

    local, domain = cleaned.split("@")
    if not local or not domain:
        return False

    if "." not in domain:
        return False

    if not all(domain.split(".")):
        return False

    return True


def select_email(provider_a, provider_b, eligible):
    """Pick the first valid email from Provider A, then Provider B."""
    if eligible is not True:
        return {"email": None, "source": None, "status": "Not eligible"}

    for source, candidate in (("Provider A", provider_a), ("Provider B", provider_b)):
        if is_valid_email(candidate):
            return {
                "email": normalise_email(candidate),
                "source": source,
                "status": "Format validated",
            }

    return {"email": None, "source": None, "status": "Needs research"}

def enrich_contact(fetch_a, fetch_b, eligible):
    """Call providers only when required, with timeout fallback."""

    if eligible is not True:
        return {
            "email": None,
            "source": None,
            "status": "Not eligible",
        }

    errors = []

    for source, fetch in (
        ("Provider A", fetch_a),
        ("Provider B", fetch_b),
    ):
        try:
            candidate = fetch()
        except TimeoutError:
            errors.append(f"{source}: timeout")
            continue

        if is_valid_email(candidate):
            result = {
                "email": normalise_email(candidate),
                "source": source,
                "status": "Format validated",
            }

            if errors:
                result["errors"] = errors

            return result

    result = {
        "email": None,
        "source": None,
        "status": "Enrichment failed" if errors else "Needs research",
    }

    if errors:
        result["errors"] = errors

    return result

if __name__ == "__main__":
    for value in [" ALEX@ACME.COM ", "N/A", "   ", "Unknown", None, 123]:
        print(repr(value), "->", repr(normalise_email(value)))
