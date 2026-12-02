"""Loader for data/processed/entry_fees.json (Indian-adult entry fees).

Keyed by `heritage.json` id (e.g. ``taj-mahal``). Returns the Indian adult
ticket price together with its cost_status and source_url, so the itinerary
generator does not have to rely on LLM output for entry fees.
"""

import json
import os
from pathlib import Path
from typing import Any


DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "processed"
    / "entry_fees.json"
)


class EntryFeeDataError(RuntimeError):
    """Raised when the entry-fees dataset is missing or malformed."""


class EntryFeeRepository:
    def __init__(self, data_path: Path | None = None):
        self._path = Path(
            data_path
            or os.getenv("ENTRY_FEES_DATA_PATH")
            or DEFAULT_DATA_PATH
        )
        self._fees: dict[str, dict[str, Any]] | None = None

    def _load(self) -> dict[str, dict[str, Any]]:
        if self._fees is None:
            try:
                raw = json.loads(
                    self._path.read_text(encoding="utf-8-sig")
                )
                if not isinstance(raw, dict):
                    raise ValueError("Expected a JSON object.")
                self._fees = raw
            except FileNotFoundError:
                self._fees = {}
            except (ValueError, TypeError) as exc:
                raise EntryFeeDataError(
                    f"Entry-fees data at {self._path} is malformed: {exc}"
                ) from exc
        return self._fees

    def get(
        self, heritage_id: str
    ) -> tuple[float | None, str, str | None]:
        """Return (amount_inr, cost_status, source_url) for an id.

        Falls back to (None, "unknown", None) when there is no record.
        A record with ``amount`` of 0 is honoured as a real value.
        """
        if not isinstance(heritage_id, str) or not heritage_id.strip():
            return None, "unknown", None

        key = heritage_id.strip()
        if key.startswith("place-"):
            key = key[len("place-"):]

        record = self._load().get(key)
        if record is None:
            return None, "unknown", None

        amount = record.get("indian_adult")
        status = (record.get("status") or "unknown").lower()
        if status not in {"verified", "estimated", "unknown"}:
            status = "unknown"
        if amount is None and status != "unknown":
            status = "unknown"
        source_url = record.get("source_url")
        if not isinstance(source_url, str) or not source_url.strip():
            source_url = None
        return amount, status, source_url
