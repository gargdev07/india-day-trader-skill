"""The immutable event ledger: SQLite, append-only, hash-chained, with numbered migrations.

Every change to paper-trading state is one event here, written and committed BEFORE it takes
effect. Broker state is only ever a replay of these events, so a crash cannot leave the two apart
and a restart recovers exactly. Triggers refuse UPDATE and DELETE on events, and each event stores
the sha256 of the one before it, so an edit made around the triggers breaks verify().

No credentials or tokens belong here: the paper broker has none.
"""

import contextlib
import hashlib
import json
import sqlite3
from pathlib import Path

GENESIS = "0" * 64
MIGRATIONS = [
    (1, """
    CREATE TABLE events (
        seq INTEGER PRIMARY KEY,
        at TEXT NOT NULL,
        kind TEXT NOT NULL,
        payload TEXT NOT NULL,
        prev TEXT NOT NULL,
        hash TEXT NOT NULL
    );
    CREATE INDEX events_kind ON events(kind);
    CREATE TRIGGER events_no_update BEFORE UPDATE ON events
        BEGIN SELECT RAISE(ABORT, 'the ledger is append-only'); END;
    CREATE TRIGGER events_no_delete BEFORE DELETE ON events
        BEGIN SELECT RAISE(ABORT, 'the ledger is append-only'); END;
    """),
]


class LedgerError(RuntimeError):
    pass


class LedgerDamaged(LedgerError):
    """The hash chain does not verify: nothing built on this ledger can be trusted."""


def _digest(seq, at, kind, payload, prev):
    return hashlib.sha256(json.dumps([seq, at, kind, payload, prev]).encode()).hexdigest()


class Ledger:
    # False only inside scratch(): a throwaway replay ledger in a temporary folder, deleted afterwards. Every real
    # ledger (the books, the shadow books) stays synchronous=FULL: each event on disk before the call returns.
    _durable = True

    def __init__(self, path, *, read_only=False):
        self.path = str(path)
        self.durable = Ledger._durable
        if read_only:
            uri = Path(self.path).resolve().as_uri() + "?mode=ro"
            self.db = sqlite3.connect(uri, uri=True, timeout=5.0, isolation_level=None)
        else:
            if self.path != ":memory:":
                Path(self.path).parent.mkdir(parents=True, exist_ok=True)
            self.db = sqlite3.connect(self.path, timeout=5.0, isolation_level=None)
        try:
            if read_only:
                # One snapshot for verification and event reads, even while the owner appends.
                self.db.execute("BEGIN")
            else:
                self.db.execute("PRAGMA journal_mode=WAL" if self.path != ":memory:" else "PRAGMA journal_mode=MEMORY")
                self.db.execute("PRAGMA synchronous=%s" % ("FULL" if self.durable else "OFF"))
                self._migrate()
            problems = self.verify()
            if problems:
                raise LedgerDamaged("; ".join(problems[:3]))
            row = self.db.execute("SELECT seq, hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            self.seq, self.last = row if row else (0, GENESIS)
        except (sqlite3.Error, LedgerDamaged):
            self.db.close()
            raise

    def _migrate(self):
        self.db.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY, applied_at TEXT "
                        "DEFAULT CURRENT_TIMESTAMP)")
        have = {r[0] for r in self.db.execute("SELECT version FROM schema_version")}
        for version, sql in MIGRATIONS:
            if version in have:
                continue
            self.db.executescript("BEGIN;\n%s\nINSERT INTO schema_version(version) VALUES (%d);\nCOMMIT;" % (sql, version))

    def schema_version(self):
        return self.db.execute("SELECT MAX(version) FROM schema_version").fetchone()[0]

    def append(self, at, kind, payload):
        """Write one event, committed before returning. -> the event dict. Raises sqlite3.Error on failure,
        with nothing written and the chain position unchanged."""
        text = json.dumps(payload, sort_keys=True, default=str)
        seq = self.seq + 1
        h = _digest(seq, at, kind, text, self.last)
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self.db.execute("INSERT INTO events(seq, at, kind, payload, prev, hash) VALUES (?,?,?,?,?,?)",
                            (seq, at, kind, text, self.last, h))
            self.db.execute("COMMIT")
        except sqlite3.Error:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        self.seq, self.last = seq, h
        return {"seq": seq, "at": at, "kind": kind, "payload": json.loads(text)}

    def events(self, kind=None):
        q = "SELECT seq, at, kind, payload FROM events" + (" WHERE kind = ?" if kind else "") + " ORDER BY seq"
        for seq, at, k, payload in self.db.execute(q, (kind,) if kind else ()):
            yield {"seq": seq, "at": at, "kind": k, "payload": json.loads(payload)}

    def verify(self):
        """-> list of problems (empty when the chain is intact)."""
        prev, out, n = GENESIS, [], 0
        for seq, at, kind, payload, p, h in self.db.execute("SELECT seq, at, kind, payload, prev, hash FROM events "
                                                            "ORDER BY seq"):
            n += 1
            if seq != n:
                out.append("event %d: missing (found %d)" % (n, seq))
                n = seq
            if p != prev:
                out.append("event %d: chain broken" % seq)
            if _digest(seq, at, kind, payload, p) != h:
                out.append("event %d: content changed after it was written" % seq)
            prev = h
        return out

    def backup(self, target):
        Path(target).parent.mkdir(parents=True, exist_ok=True)
        dest = sqlite3.connect(str(target))
        try:
            self.db.backup(dest)
        finally:
            dest.close()
        return str(target)

    def close(self):
        self.db.close()


@contextlib.contextmanager
def scratch():
    """Ledgers opened inside are throwaway replays: no fsync per event (20 Nov 2026: the after-close session report
    replayed the day at ~10 events/s, 3 hours, because each of ~100,000 events was forced to disk)."""
    old = Ledger._durable
    Ledger._durable = False
    try:
        yield
    finally:
        Ledger._durable = old
