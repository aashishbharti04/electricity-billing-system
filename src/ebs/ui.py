"""Terminal UI helpers: colours, banners, the footer, prompts and states.

These are the console equivalents of the requested UI/UX improvements:
- "color hierarchy"  -> semantic colours (success / warning / error / muted)
- "loading states"   -> a spinner context manager
- "empty states"     -> :func:`empty_state`
- "error states"     -> :func:`error`
- "dark/light mode"  -> auto colour-detection that degrades to plain text
- "footer"           -> :func:`footer` with contact & social links

Colours are emitted via ANSI escape codes. On Windows, ``colorama`` (if present)
enables them; otherwise output gracefully degrades to uncoloured text.
"""

from __future__ import annotations

import contextlib
import itertools
import os
import sys
import threading
import time
from collections.abc import Iterator

# --- encoding safety --------------------------------------------------------
# The UI uses Unicode box-drawing characters and symbols. On legacy Windows
# consoles (cp1252) these would raise UnicodeEncodeError, so we reconfigure the
# streams to UTF-8 and replace anything that still can't be encoded.
for _stream in (sys.stdout, sys.stderr):
    # Some streams (e.g. captured pipes) can't be reconfigured; ignore those.
    with contextlib.suppress(AttributeError, ValueError):
        _stream.reconfigure(encoding="utf-8", errors="replace")

# --- colour setup -----------------------------------------------------------
try:  # Optional: makes ANSI codes work on legacy Windows terminals.
    import colorama

    colorama.just_fix_windows_console()
except ImportError:  # pragma: no cover - colorama is optional.
    pass

# Colours are enabled for interactive terminals (or when FORCE_COLOR is set) and
# can always be disabled with NO_COLOR (see https://no-color.org/).
_COLOR_ENABLED = (sys.stdout.isatty() or bool(os.getenv("FORCE_COLOR"))) and (
    os.getenv("NO_COLOR") is None
)


def _c(code: str) -> str:
    return code if _COLOR_ENABLED else ""


RESET = _c("\033[0m")
BOLD = _c("\033[1m")
DIM = _c("\033[2m")
CYAN = _c("\033[36m")
GREEN = _c("\033[32m")
YELLOW = _c("\033[33m")
RED = _c("\033[31m")
BLUE = _c("\033[34m")
MAGENTA = _c("\033[35m")

APP_NAME = "Electricity Billing System"

# --- contact / social (used in the footer) ----------------------------------
CONTACT_EMAIL = "aashish@marketdoctorsonline.com"
SOCIAL_LINKS = {
    "LinkedIn": "https://in.linkedin.com/in/aashana1012",
    "GitHub": "https://github.com/aashishbharti04",
    "YouTube": "https://www.youtube.com/@CodeWithAsur",
    "Instagram": "https://www.instagram.com/asurwave1012",
}


def banner() -> None:
    """Print the application header."""
    line = "═" * 60
    print(f"{CYAN}{BOLD}{line}{RESET}")
    print(f"{CYAN}{BOLD}{APP_NAME.center(60)}{RESET}")
    print(f"{DIM}{'Secure • Open Source • Community Driven'.center(60)}{RESET}")
    print(f"{CYAN}{BOLD}{line}{RESET}")


def footer() -> None:
    """Print the professional footer with contact info and social links."""
    line = "─" * 60
    print(f"\n{DIM}{line}{RESET}")
    print(f"{BOLD}Contact:{RESET}  {CONTACT_EMAIL}")
    for name, url in SOCIAL_LINKS.items():
        print(f"{DIM}{name:>9}:{RESET} {CYAN}{url}{RESET}")
    print(f"{DIM}© {APP_NAME}. All rights reserved.{RESET}")
    print(f"{DIM}Open source — free for educational, learning and community use.{RESET}")
    print(f"{DIM}{line}{RESET}")


# --- semantic message helpers ------------------------------------------------
def success(message: str) -> None:
    print(f"{GREEN}✔ {message}{RESET}")


def warning(message: str) -> None:
    print(f"{YELLOW}⚠ {message}{RESET}")


def error(message: str) -> None:
    print(f"{RED}✖ {message}{RESET}")


def info(message: str) -> None:
    print(f"{BLUE}ℹ {message}{RESET}")


def heading(message: str) -> None:
    print(f"\n{BOLD}{MAGENTA}{message}{RESET}")


def empty_state(message: str) -> None:
    """Render a friendly 'nothing here yet' state."""
    print(f"{DIM}┄┄┄ {message} ┄┄┄{RESET}")


# --- input helpers -----------------------------------------------------------
def prompt(label: str) -> str:
    return input(f"{CYAN}›{RESET} {label}: ").strip()


def prompt_int(label: str) -> int:
    """Prompt until a valid integer is entered."""
    while True:
        raw = prompt(label)
        try:
            return int(raw)
        except ValueError:
            error("Please enter a whole number.")


def confirm(label: str = "Do you want to continue?") -> bool:
    return prompt(f"{label} (yes/no)").lower() in {"y", "yes"}


# --- loading state -----------------------------------------------------------
@contextlib.contextmanager
def spinner(message: str) -> Iterator[None]:
    """A minimal loading spinner for operations that take a moment."""
    if not _COLOR_ENABLED:
        print(f"{message} ...")
        yield
        return

    stop = threading.Event()

    def _spin() -> None:
        for frame in itertools.cycle("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"):
            if stop.is_set():
                break
            sys.stdout.write(f"\r{CYAN}{frame}{RESET} {message} ")
            sys.stdout.flush()
            time.sleep(0.08)

    worker = threading.Thread(target=_spin, daemon=True)
    worker.start()
    try:
        yield
    finally:
        stop.set()
        worker.join()
        sys.stdout.write("\r" + " " * (len(message) + 4) + "\r")
        sys.stdout.flush()
