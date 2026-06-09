"""Interactive command-line interface.

This orchestrates the menus and user flows. It replaces the original monolithic
``EBS-2.py`` script while preserving every feature:
    new/existing user, add/delete customer, transactions (with late fine + GST),
    view customer details, and the billing chart.
"""

from __future__ import annotations

import datetime as dt

from . import auth, ui
from .billing import (
    compute_bill,
    has_outstanding_bill,
    meter_reading,
    record_transaction,
)
from .config import BILLING
from .customers import (
    Customer,
    create_customer,
    delete_account,
    generate_account_number,
)
from .database import DatabaseError, init_schema
from .reports import show_billing_chart, show_customer_details
from .validators import (
    validate_email,
    validate_non_empty,
    validate_phone,
    validate_pincode,
)


def _register_flow() -> None:
    ui.heading("Register New User")
    username = ui.prompt("Choose a username")
    password = ui.prompt("Choose a password")
    confirm = ui.prompt("Confirm your password")
    if password != confirm:
        ui.error("Passwords do not match. Please try again.")
        return
    try:
        with ui.spinner("Creating your account"):
            auth.register_user(username, password)
    except ValueError as exc:
        ui.error(str(exc))
        return
    ui.success(f"Account created for {username!r}. You can now log in.")


def _add_customer_flow(username: str) -> None:
    ui.heading("Add New Customer")
    account_no = generate_account_number()
    ui.info(f"Your new account number is {account_no}")
    try:
        customer = Customer(
            account_no=account_no,
            box_id=validate_non_empty(ui.prompt("Meter Box ID"), "Meter Box ID"),
            bank_name=validate_non_empty(ui.prompt("Bank Name"), "Bank Name"),
            bank_branch=validate_non_empty(ui.prompt("Bank Branch"), "Bank Branch"),
            name=validate_non_empty(ui.prompt("Full Name"), "Name"),
            address=validate_non_empty(ui.prompt("Address"), "Address"),
            area_code=validate_pincode(ui.prompt("Area PIN Code")),
            phone_no=validate_phone(ui.prompt("Phone Number")),
            email=validate_email(ui.prompt("Email")),
        )
    except ValueError as exc:
        ui.error(str(exc))
        return
    with ui.spinner("Saving customer"):
        create_customer(customer, owner=username)
    ui.success(f"Customer {customer.name!r} added with account number {account_no}.")


def _delete_account_flow() -> None:
    ui.heading("Delete Account")
    ui.warning("This permanently deletes the customer and all related transactions.")
    account_no = ui.prompt_int("Account number to delete")
    username = ui.prompt("Associated username (leave blank to keep the login)")
    if not ui.confirm("Are you sure?"):
        ui.info("Deletion cancelled.")
        return
    with ui.spinner("Deleting account"):
        deleted = delete_account(account_no, username)
    if deleted:
        ui.success("Account deleted. Thank you for using our software.")
    else:
        ui.empty_state(f"No customer found with account number {account_no}")


def _transaction_flow() -> None:
    ui.heading("New Transaction")
    account_no = ui.prompt_int("Account number")

    if has_outstanding_bill(account_no):
        ui.warning("This account already has an unpaid bill on record.")

    today = dt.date.today()
    due_date = today + dt.timedelta(days=BILLING.due_in_days)
    units = meter_reading()
    bill = compute_bill(units, billed_on=today, due_date=due_date)

    cur = BILLING.currency_symbol
    ui.info(f"You have consumed {units} units of electricity.")
    print(f"  Rate         : {cur}{BILLING.unit_rate} per unit")
    print(f"  Base amount  : {cur}{bill.base_amount}")
    if bill.is_overdue:
        ui.warning(f"Overdue by {bill.overdue_days} day(s); fine = {cur}{bill.fine}")
    print(f"  GST ({int(BILLING.gst_rate * 100)}%)    : {cur}{bill.gst}")
    print(f"  {ui.BOLD}Total payable: {cur}{bill.total_amount}{ui.RESET}")

    paid = ui.confirm("Pay this bill now?")
    record_transaction(account_no, bill, billed_on=today, paid=paid)
    if paid:
        ui.success("Transaction successful. You have paid the bill.")
    else:
        ui.warning("Bill saved as unpaid. Please pay it soon to avoid extra fines.")


def _user_menu(username: str) -> None:
    """The post-login menu loop."""
    options = {
        "1": "Account Settings",
        "2": "New Transaction",
        "3": "View Customer Details",
        "4": "Billing Chart",
        "5": "Log out",
    }
    while True:
        ui.heading(f"Main Menu — logged in as {username}")
        for key, label in options.items():
            print(f"  {key}. {label}")
        choice = ui.prompt("Enter your choice")

        if choice == "1":
            ui.heading("Account Settings")
            print("  1. New Customer")
            print("  2. Delete Existing Account")
            sub = ui.prompt("Enter your choice")
            if sub == "1":
                _add_customer_flow(username)
            elif sub == "2":
                _delete_account_flow()
            else:
                ui.error("Invalid choice.")
        elif choice == "2":
            _transaction_flow()
        elif choice == "3":
            show_customer_details(ui.prompt_int("Account number"))
        elif choice == "4":
            show_billing_chart()
        elif choice == "5":
            ui.info("Logged out.")
            return
        else:
            ui.error("Invalid choice. Please select 1-5.")


def _login_flow() -> None:
    ui.heading("Existing User Login")
    username = ui.prompt("Username")
    password = ui.prompt("Password")
    with ui.spinner("Authenticating"):
        ok = auth.authenticate(username, password)
    if ok:
        ui.success(f"Welcome back, {username}!")
        _user_menu(username)
    else:
        ui.error("Username or password is incorrect.")


def run() -> int:
    """Application entry point. Returns a process exit code."""
    ui.banner()
    try:
        with ui.spinner("Connecting to the database"):
            init_schema()
    except DatabaseError as exc:
        ui.error(str(exc))
        ui.footer()
        return 1

    try:
        while True:
            print()
            ui.info(dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            print("  1. New User")
            print("  2. Existing User")
            print("  3. Exit")
            choice = ui.prompt("Enter your choice")

            if choice == "1":
                _register_flow()
            elif choice == "2":
                _login_flow()
            elif choice == "3":
                break
            else:
                ui.error("Invalid choice. Please select 1-3.")
    except (KeyboardInterrupt, EOFError):
        print()
        ui.info("Interrupted.")
    except DatabaseError as exc:
        ui.error(str(exc))
        ui.footer()
        return 1

    ui.success("Thank you! Visit again.")
    ui.footer()
    return 0
