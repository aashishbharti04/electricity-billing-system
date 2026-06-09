"""Reporting: customer detail view and the billing chart."""

from __future__ import annotations

from . import ui
from .config import BILLING
from .customers import fetch_billing_series, fetch_transactions, get_customer


def show_customer_details(account_no: int) -> None:
    """Print a customer's profile and transaction history (with empty states)."""
    customer = get_customer(account_no)
    if customer is None:
        ui.empty_state(f"No customer found with account number {account_no}")
        return

    cur = BILLING.currency_symbol
    ui.heading("Customer Details")
    print(f"  Account Number : {customer.account_no}")
    print(f"  Name           : {customer.name}")
    print(f"  Meter Box ID   : {customer.box_id}")
    print(f"  Bank           : {customer.bank_name} ({customer.bank_branch})")
    print(f"  Address        : {customer.address}")
    print(f"  Area Code      : {customer.area_code}")
    print(f"  Phone          : {customer.phone_no}")
    print(f"  Email          : {customer.email}")

    transactions = fetch_transactions(account_no)
    ui.heading("Transaction History")
    if not transactions:
        ui.empty_state("No transactions recorded yet")
        return

    for units, billed_on, base, fine, gst, total, paid in transactions:
        status = ui.GREEN + "PAID" + ui.RESET if paid else ui.YELLOW + "UNPAID" + ui.RESET
        print(
            f"  • {billed_on}  units={units:<4}  base={cur}{base}  "
            f"fine={cur}{fine}  gst={cur}{gst}  total={cur}{total}  [{status}]"
        )


def show_billing_chart() -> None:
    """Plot total amount per account. Degrades gracefully without matplotlib."""
    series = fetch_billing_series()
    if not series:
        ui.empty_state("No billing data to chart yet")
        return

    try:
        import matplotlib.pyplot as plt
    except ImportError:
        ui.warning("matplotlib is not installed; showing a text summary instead.")
        ui.info("Install it with: pip install matplotlib")
        for account_no, total in series:
            bar = "█" * max(1, int(total / max(t for _, t in series) * 30))
            print(f"  {account_no}: {bar} {BILLING.currency_symbol}{total}")
        return

    accounts = [str(acc) for acc, _ in series]
    totals = [total for _, total in series]
    plt.figure(figsize=(8, 4))
    plt.bar(accounts, totals, color="#2563eb")
    plt.title("Total Billed Amount per Account")
    plt.xlabel("Account Number")
    plt.ylabel(f"Total ({BILLING.currency_symbol})")
    plt.tight_layout()
    plt.show()
