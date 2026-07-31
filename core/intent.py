"""Maps a plain-English command to one of a fixed set of backend actions.

Deliberately NOT an LLM-writes-arbitrary-code approach: the model (or, offline, these
regexes) only picks which of a small, safe function set to call and with what arguments.
That keeps the pipeline deterministic and auditable, per the client's maintainability ask.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Intent:
    action: str  # "impute" | "describe" | "plot" | "forecast" | "unknown"
    column: str | None = None
    strategy: str | None = None

    def as_dict(self) -> dict:
        return {"action": self.action, "column": self.column, "strategy": self.strategy}


_STRATEGY_WORDS = {
    "mean": "mean",
    "average": "mean",
    "median": "median",
    "mode": "mode",
    "most common": "mode",
    "forward fill": "forward_fill",
    "ffill": "forward_fill",
    "drop": "drop",
    "delete": "drop",
    "remove": "drop",
}


def _find_strategy(text: str) -> str | None:
    for word, strategy in _STRATEGY_WORDS.items():
        if word in text:
            return strategy
    return None


def _find_column(text: str, columns: list[str]) -> str | None:
    lowered = text.lower()
    for col in columns:
        if col.lower() in lowered:
            return col
    return None


def parse_command(text: str, columns: list[str]) -> Intent:
    """Rule-based intent classifier. Cheap, deterministic, no external API required."""
    lowered = text.strip().lower()

    if any(w in lowered for w in ("forecast", "predict", "trend")):
        column = _find_column(lowered, columns)
        return Intent(action="forecast", column=column)

    if any(w in lowered for w in ("plot", "chart", "graph", "visuali")):
        column = _find_column(lowered, columns)
        return Intent(action="plot", column=column)

    if any(w in lowered for w in ("describe", "summary", "summarize", "stats", "statistics")):
        return Intent(action="describe")

    if any(w in lowered for w in ("fill", "impute", "clean", re.escape("null"))) or _find_strategy(lowered):
        column = _find_column(lowered, columns)
        strategy = _find_strategy(lowered)
        return Intent(action="impute", column=column, strategy=strategy)

    return Intent(action="unknown")
