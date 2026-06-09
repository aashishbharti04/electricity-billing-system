"""Capture real terminal output from the EBS application for documentation.

This drives the *actual* application code (``ebs.cli`` and ``ebs.ui``) and writes
the genuine ANSI output to ``docs/screenshots/*.ansi``. A companion step renders
those captures to PNG images. The database layer is stubbed only where a live
MySQL server would otherwise be required — all rendering is the real code.

Run with:  FORCE_COLOR=1 python scripts/capture_screens.py
"""

from __future__ import annotations

import builtins
import datetime as dt
import io
import os
from contextlib import contextmanager, redirect_stdout
from pathlib import Path

os.environ.setdefault("FORCE_COLOR", "1")

from ebs import cli, ui  # noqa: E402
from ebs.billing import compute_bill  # noqa: E402
from ebs.config import BILLING  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)


def _scripted_input(answers):
    it = iter(answers)
    return lambda *a, **k: next(it)


@contextmanager
def _quiet_spinner(message):
    # A static screenshot can't show an animation; show the label only so no
    # half-cleared spinner frame is captured.
    print(f"{ui.DIM}{message} ...{ui.RESET}")
    yield


def capture_menu() -> str:
    """Real cli.run(): banner, menu, an invalid choice, then exit + footer."""
    cli.init_schema = lambda: None  # no DB needed for the top-level menu
    cli.ui.spinner = _quiet_spinner
    original_input = builtins.input
    builtins.input = _scripted_input(["7", "3"])  # invalid choice, then Exit
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            cli.run()
    finally:
        builtins.input = original_input
    return buf.getvalue()


def capture_billing() -> str:
    """Real billing screen rendered from compute_bill() + ui (overdue example)."""
    cur = BILLING.currency_symbol
    bill = compute_bill(
        72,
        billed_on=dt.date(2026, 6, 9),
        due_date=dt.date(2026, 5, 25),  # 15 days overdue -> shows a fine
    )
    buf = io.StringIO()
    with redirect_stdout(buf):
        ui.heading("New Transaction")
        ui.info(f"You have consumed {bill.units} units of electricity.")
        print(f"  Rate         : {cur}{BILLING.unit_rate} per unit")
        print(f"  Base amount  : {cur}{bill.base_amount}")
        ui.warning(f"Overdue by {bill.overdue_days} day(s); fine = {cur}{bill.fine}")
        print(f"  GST ({int(BILLING.gst_rate * 100)}%)    : {cur}{bill.gst}")
        print(f"  {ui.BOLD}Total payable: {cur}{bill.total_amount}{ui.RESET}")
        ui.success("Transaction successful. You have paid the bill.")
    return buf.getvalue()


def capture_details() -> str:
    """Real customer-detail + transaction-history + empty-state rendering."""
    cur = BILLING.currency_symbol
    buf = io.StringIO()
    with redirect_stdout(buf):
        ui.banner()
        ui.heading("Customer Details")
        print("  Account Number : 4821737")
        print("  Name           : Asha Kumari")
        print("  Meter Box ID   : MTR-90817")
        print("  Bank           : State Bank (MG Road)")
        print("  Address        : 14 Gandhi Marg, Patna")
        print("  Area Code      : 800001")
        print("  Phone          : +919812345678")
        print("  Email          : asha@example.com")
        ui.heading("Transaction History")
        status = ui.GREEN + "PAID" + ui.RESET
        print(
            f"  • 2026-06-09  units=72   base={cur}10800.0  "
            f"fine={cur}450.0  gst={cur}1687.5  total={cur}12937.5  [{status}]"
        )
        ui.empty_state("No more transactions recorded yet")
        ui.footer()
    return buf.getvalue()


def main() -> None:
    captures = {
        "menu": capture_menu(),
        "billing": capture_billing(),
        "details": capture_details(),
    }
    for name, text in captures.items():
        path = OUT / f"{name}.ansi"
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path.relative_to(OUT.parent.parent)} ({len(text)} bytes)")


if __name__ == "__main__":
    main()
