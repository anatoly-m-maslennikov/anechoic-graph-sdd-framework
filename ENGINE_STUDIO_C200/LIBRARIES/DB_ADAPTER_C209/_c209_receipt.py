"""Pure C209 check for a decoded write receipt."""


def write_receipt_matches(
    expected_connection: str,
    expected_transaction: str,
    actual_connection: str,
    actual_transaction: str,
    commit_id: str,
    settlement: str,
) -> bool:
    if actual_connection != expected_connection:
        return False
    if actual_transaction != expected_transaction:
        return False
    if commit_id == "":
        return False
    return settlement == "committed"
