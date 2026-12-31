MONTHLY_LIMIT = 75_000_000


def verify_recipient(phone_number: str, accounts: dict) -> dict:
    """REQ-01 (TC-01): Verify recipient by registered synthetic phone number."""
    if not phone_number or not isinstance(phone_number, str):
        return {"found": False, "error": "Invalid phone number"}

    user = accounts.get(phone_number)
    if user:
        return {"found": True, "name": user["name"]}
    return {"found": False, "error": "Recipient not found"}


def validate_transfer_amount(amount, remaining_limit: int = MONTHLY_LIMIT) -> dict:
    """REQ-02 (TC-04) & REQ-03 (TC-06/TC-07): Validate amount and monthly limit."""
    if amount is None or amount == "":
        return {"valid": False, "error": "Amount is required"}

    if not isinstance(amount, (int, float)) or isinstance(amount, bool):
        return {"valid": False, "error": "Amount must be numeric"}

    if amount <= 0:
        return {"valid": False, "error": "Amount must be positive"}

    if amount >= remaining_limit:
        return {"valid": False, "error": "Monthly limit exceeded"}

    return {"valid": True, "amount": amount}


def process_transfer(
    tx_id: str,
    sender_phone: str,
    amount: int,
    accounts: dict,
    processed_txs: set,
) -> dict:
    """REQ-04 (TC-10): Process transfer once using transaction ID idempotency."""
    if tx_id in processed_txs:
        return {
            "status": "duplicate",
            "message": "Transaction already processed",
            "debited": False,
        }

    sender = accounts.get(sender_phone)
    if not sender:
        return {"status": "error", "message": "Sender not found", "debited": False}

    validation = validate_transfer_amount(amount)
    if not validation["valid"]:
        return {"status": "error", "message": validation["error"], "debited": False}

    if sender["balance"] < amount:
        return {"status": "error", "message": "Insufficient funds", "debited": False}

    sender["balance"] -= amount
    processed_txs.add(tx_id)
    return {
        "status": "success",
        "tx_id": tx_id,
        "debited": True,
        "new_balance": sender["balance"],
    }
    ы
