from src.rules import is_revenue_status, is_valid_amount, is_valid_customer, is_valid_status
from src.sample_orders import generate_orders


def test_amount_and_customer_rules():
    assert is_valid_amount(0) is True
    assert is_valid_amount(-1) is False
    assert is_valid_customer("C0001") is True
    assert is_valid_customer("  ") is False
    assert is_valid_status("PAID") is True
    assert is_valid_status("UNKNOWN") is False
    assert is_revenue_status("SHIPPED") is True
    assert is_revenue_status("CANCELLED") is False


def test_sample_orders_injects_quality_issues():
    rows = generate_orders(n=200)
    assert any(r["amount"] < 0 for r in rows)
    assert any(r["customer_id"] == "" for r in rows)
    assert len(rows) == 201  # includes intentional duplicate