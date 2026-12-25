import pytest
from src.transfer_service import (
    verify_recipient,
    validate_transfer_amount,
    process_transfer,
    MONTHLY_LIMIT,
)


@pytest.fixture
def synthetic_env():
    """Reusable synthetic test environment reset before every test."""
    return {
        "accounts": {
            "+77011112233": {"name": "Sabina A.", "balance": 100_000},
            "+77014445566": {"name": "Aruzhan Y.", "balance": 50_000},
        },
        "processed_txs": set(),
    }


def test_tc01_verify_valid_recipient(synthetic_env):
    """TC-01 (REQ-01, R3): Valid registered phone number identifies recipient."""
    result = verify_recipient("+77014445566", synthetic_env["accounts"])
    assert result["found"] is True
    assert result["name"] == "Aruzhan Y."


@pytest.mark.parametrize("invalid_amount", [0, -500, "", None, "ABC"])
def test_tc04_reject_invalid_transfer_amount(invalid_amount):
    """TC-04 (REQ-02, R2): Reject zero, negative, empty, and non-numeric amounts."""
    result = validate_transfer_amount(invalid_amount)
    assert result["valid"] is False
    assert "error" in result


def test_tc06_tc07_monthly_limit_boundary():
    """TC-06 & TC-07 (REQ-03, R2): Exact limit accepted, one above rejected."""
    at_limit = validate_transfer_amount(MONTHLY_LIMIT)
    above_limit = validate_transfer_amount(MONTHLY_LIMIT + 1)

    assert at_limit["valid"] is True
    assert above_limit["valid"] is False
    assert above_limit["error"] == "Monthly limit exceeded"


def test_tc10_prevent_duplicate_transaction(synthetic_env):
    """TC-10 (REQ-04, R1): Repeated transaction ID must not debit twice."""
    tx_id = "TX-2026-0001"
    sender = "+77011112233"
    initial_balance = synthetic_env["accounts"][sender]["balance"]

    first_run = process_transfer(
        tx_id, sender, 5_000, synthetic_env["accounts"], synthetic_env["processed_txs"]
    )
    second_run = process_transfer(
        tx_id, sender, 5_000, synthetic_env["accounts"], synthetic_env["processed_txs"]
    )

    assert first_run["status"] == "success"
    assert first_run["debited"] is True
    assert second_run["status"] == "duplicate"
    assert second_run["debited"] is False
    assert synthetic_env["accounts"][sender]["balance"] == initial_balance - 5_000
    