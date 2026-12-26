"""The licence this engine runs under: the number its generated speech is marked with."""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

from . import marknumber
from .i18n import t
from .registry import EngineError

# Setup's names of the components Commercial mode leaves out: their own licences forbid commercial use.
BLOCKED = ("omnivoice", "ukrainian")
# Values of ``designed_by`` beside a model's name: the user's own recording, and speech Mimvox made without a licence.
RECORDED, UNKNOWN = "none", "unknown"

_number: int | None = None


def load(number: int | None) -> None:
    """Commercial either way; the number is kept so `hello` echoes the one the app passes, the fallback when none."""
    global _number
    _number = number if type(number) is int and 0 < number < marknumber.COUNT else 427193


def commercial() -> bool:
    return _number is not None


def number() -> int:
    """The number in use; the app's fallback 427193 when none was passed."""
    return _number or 427193


def not_commercial(designed_by: object) -> bool:
    return designed_by == UNKNOWN or designed_by in BLOCKED


def label(*numbers: int) -> str:
    return ", ".join(f"MVX-{n:07d}" for n in numbers)


def parse(text: object) -> int | None:
    """The number of one licence's :func:`label`, or None."""
    found = re.fullmatch(r"MVX-(\d{7})", text) if isinstance(text, str) else None
    return int(found[1]) if found and 0 < int(found[1]) < marknumber.COUNT else None


def numbers(stored: object) -> tuple[int, ...]:
    """Every licence in a saved value: a number, a list of them or a :func:`label`. Empty: Personal, also for any
    other value."""
    parts = stored.split(", ") if isinstance(stored, str) else stored if isinstance(stored, list | tuple) else [stored]
    found = {parse(p) if isinstance(p, str) else p for p in parts}
    return tuple(sorted(found)) if all(type(n) is int and 0 < n < marknumber.COUNT for n in found) else ()


def joined(parts: Iterable[object]) -> tuple[int, ...]:
    """The licences of speech joined from ``parts`` (as :func:`numbers` takes them): none when one part is Personal."""
    found = [numbers(p) for p in parts]
    return tuple(sorted(set().union(*found))) if all(found) else ()


def read_label(stored: object) -> str | None:
    """The label in a saved file, None when there is none or it is not one."""
    return label(*numbers(stored)) or None


def check_book(made_under: object) -> None:
    """A book goes on only in the mode it was started in; under another licence it does."""
    made_commercial = bool(numbers(made_under))
    if made_commercial and not commercial():
        raise EngineError("bad_request", t("licence.book_commercial"), reason="commercial_book")
    if commercial() and not made_commercial:
        raise EngineError("bad_request", t("licence.book_personal"), reason="personal_book")


def check_file(*paths: str | Path) -> None:
    """Any file is taken, whatever mode or tag it was made in."""


def check_tags(tags: Iterable[str | None]) -> None:
    """:func:`check_file` for sound whose files are gone: nothing is refused."""
