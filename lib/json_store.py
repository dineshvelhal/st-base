"""Tiny JSON-file record store (list of dicts with an ``id`` field) under the workspace folder.

Good enough for samples and small internal tools; swap for a database when needed.
"""
import json
import logging
import uuid
from pathlib import Path

from lib import settings

LOG = logging.getLogger(__name__)


class JsonStore:
    """Records (dicts with an ``id``) stored as a JSON list in ``workspace/<file_name>``."""

    def __init__(self, file_name: str, workspace: Path = settings.WORKSPACE):
        self.path = workspace / file_name

    def all(self) -> list[dict]:
        """All records; an empty list if the file doesn't exist yet."""
        if not self.path.exists():
            return []
        with self.path.open(encoding="utf-8") as f:
            return json.load(f)

    def get(self, record_id: str) -> dict | None:
        """The record with this id, or None."""
        return next((r for r in self.all() if r["id"] == record_id), None)

    def save_all(self, records: list[dict]) -> None:
        """Replace the whole file atomically (write a temp file, then rename)."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, default=str)
        tmp.replace(self.path)  # atomic on the same filesystem

    def add(self, record: dict) -> dict:
        """Append a record with a new 8-character id and return it."""
        record = {"id": uuid.uuid4().hex[:8], **record}
        self.save_all([*self.all(), record])
        LOG.info(f"{self.path.name}: added {record['id']}")
        return record

    def update(self, record_id: str, changes: dict) -> None:
        """Merge ``changes`` into the record. Raises KeyError if the id doesn't exist."""
        records = self.all()
        for r in records:
            if r["id"] == record_id:
                r.update(changes)
                break
        else:
            raise KeyError(record_id)
        self.save_all(records)
        LOG.info(f"{self.path.name}: updated {record_id}")

    def delete(self, record_id: str) -> None:
        """Remove the record with this id (no error if it doesn't exist)."""
        records = [r for r in self.all() if r["id"] != record_id]
        self.save_all(records)
        LOG.info(f"{self.path.name}: deleted {record_id}")
