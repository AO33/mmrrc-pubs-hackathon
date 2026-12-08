"""Per-record store for what NCBI returns (``.cache/records/<name>.sqlite``).

The harvester asks NCBI for records in batches. Caching whole batch responses
is fragile: one new paper shifts every batch boundary and the next run
re-downloads everything. Storing each record under its own identifier means a
re-run only fetches what it has not seen. Delete the file to refresh.
"""

from __future__ import annotations

import json
import sqlite3
import zlib

from .registry import ROOT

DIR = ROOT / ".cache" / "records"


class Store:
    def __init__(self, name: str):
        DIR.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(DIR / f"{name}.sqlite", timeout=120)
        self.db.execute("CREATE TABLE IF NOT EXISTS records (key TEXT PRIMARY KEY, value BLOB)")

    def get_many(self, keys: list[str]) -> dict:
        out = {}
        keys = list(keys)
        for i in range(0, len(keys), 500):
            chunk = keys[i : i + 500]
            marks = ",".join("?" * len(chunk))
            for key, value in self.db.execute(f"SELECT key, value FROM records WHERE key IN ({marks})", chunk):
                out[key] = json.loads(zlib.decompress(value))
        return out

    def put_many(self, mapping: dict) -> None:
        rows = [(k, zlib.compress(json.dumps(v).encode())) for k, v in mapping.items()]
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO records (key, value) VALUES (?, ?)", rows)


def fetch_through(store: Store, keys: list[str], fetch, size: int) -> dict:
    """Return ``{key: value}`` for ``keys``, calling ``fetch(chunk)`` for the missing ones.

    ``fetch`` returns a dict for its chunk; keys it does not return are stored
    as ``None`` (the record does not exist) so they are not asked for again.
    """
    have = store.get_many(keys)
    missing = [k for k in dict.fromkeys(keys) if k not in have]
    for i in range(0, len(missing), size):
        chunk = missing[i : i + size]
        got = fetch(chunk)
        got = {k: got.get(k) for k in chunk}
        store.put_many(got)
        have.update(got)
    return have
