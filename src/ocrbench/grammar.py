"""Decode stage: shared field grammars applied identically to every engine's raw text.

decode(kind, raw) -> (pred, valid). `valid` says whether the decoded text fits the field's
format; it is a rejection signal independent of the engine's confidence. None = not assessed.
Grammars are per fixture family or interface (a Testing Hub layout profile will bring its own).
"""
from __future__ import annotations

import re

from .ocr.base import normalize

RANKS = frozenset(["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"])


class Grammar:
    name = "base"

    def decode(self, kind: str, raw: str | None) -> tuple[str, bool | None]:
        raise NotImplementedError


class V0Grammar(Grammar):
    """The v0 normalisation, no validity check. Used to reproduce v0 predictions."""
    name = "v0"

    def decode(self, kind, raw):
        return normalize(kind, raw or ""), None


class FixtureV1Grammar(Grammar):
    """v0 normalisation plus format validity for the generated fixtures:
    amounts like 1,234,567; ranks 2-10, J, Q, K, A; names of 1-14 letters, digits or '_'."""
    name = "fixture-v1"
    _amount = re.compile(r"\d{1,3}(?:,\d{3})*")
    _name = re.compile(r"[A-Za-z0-9_]{1,14}")

    @classmethod
    def is_valid(cls, kind: str, pred: str) -> bool | None:
        if pred == "":
            return False
        if kind == "amount":
            return bool(cls._amount.fullmatch(pred))
        if kind == "rank":
            return pred in RANKS
        if kind == "name":
            return bool(cls._name.fullmatch(pred))
        return None

    def decode(self, kind, raw):
        pred = normalize(kind, raw or "")
        return pred, self.is_valid(kind, pred)


GRAMMARS = {g.name: g for g in (V0Grammar(), FixtureV1Grammar())}


def get(name: str) -> Grammar:
    try:
        return GRAMMARS[name]
    except KeyError:
        raise ValueError(f"unknown grammar {name!r}; known: {sorted(GRAMMARS)}") from None
