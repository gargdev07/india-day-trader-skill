"""The raw store: every downloaded file kept exactly as received, never overwritten.

    data/raw/<provider>/<dataset>/<key>            the bytes as downloaded
    data/raw/<provider>/<dataset>/<key>.meta.json  provider, dataset, key, url, retrieved_at (UTC),
                                                   sha256, bytes, status, version

A key that was "not published" (an HTTP 404 from the source) is recorded with a
meta file only, so completeness reports can tell "the exchange published
nothing that day" from "we never asked". If a later download of the same key
differs, it is stored as a new version (<key>.v2, ...) and both are kept.
"""

import datetime as _dt
import hashlib
import json
import os
from pathlib import Path

from .atomic import publish_bytes, publish_text

STATUS_OK = "ok"
STATUS_NOT_PUBLISHED = "not_published"


class StoreError(RuntimeError):
    pass


class RawStore:
    def __init__(self, root):
        self.root = Path(root) / "raw"

    def _dir(self, provider, dataset):
        d = self.root / provider / dataset
        d.mkdir(parents=True, exist_ok=True)
        return d

    def meta(self, provider, dataset, key):
        """The latest meta record for a key, or None if never fetched."""
        d = self.root / provider / dataset
        best = None
        for p in sorted(d.glob(key + "*.meta.json")) if d.exists() else []:
            m = json.loads(p.read_text(encoding="utf-8"))
            if m.get("key") == key and (best is None or m.get("version", 1) > best.get("version", 1)):
                best = m
        return best

    def latest_metas(self, provider, dataset):
        """{key: the latest meta record} for a whole dataset in one pass (meta() looks one key up by globbing, which is
        slow in a folder of thousands of files). Same choice as meta(): the highest version."""
        d = self.root / provider / dataset
        out = {}
        for p in sorted(d.glob("*.meta.json")) if d.exists() else []:
            m = json.loads(p.read_text(encoding="utf-8"))
            k = m.get("key")
            if k is not None and (k not in out or m.get("version", 1) > out[k].get("version", 1)):
                out[k] = m
        return out

    def read(self, provider, dataset, key, meta=None):
        """The bytes of the latest stored version, verified against its sha256. meta: that key's record, if already known."""
        m = meta if meta is not None else self.meta(provider, dataset, key)
        if m is None or m["status"] != STATUS_OK:
            return None
        data = (self.root / provider / dataset / m["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != m["sha256"]:
            raise StoreError("raw file %s/%s/%s does not match its recorded sha256: the raw store was "
                             "modified" % (provider, dataset, m["file"]))
        return data

    def put(self, provider, dataset, key, data, url, status=STATUS_OK, retrieved_at=None, extra=None):
        """Store bytes (or a not-published marker). Returns the meta record. Never overwrites. extra: more fields for the
        meta record (for example the HTTP status that made a key "not published")."""
        if status not in (STATUS_OK, STATUS_NOT_PUBLISHED):
            raise StoreError("unknown status %r" % status)
        d = self._dir(provider, dataset)
        prev = self.meta(provider, dataset, key)
        sha = hashlib.sha256(data).hexdigest() if status == STATUS_OK else None
        if prev is not None and status == STATUS_OK and prev["status"] == STATUS_OK and prev["sha256"] == sha:
            try:
                if self.read(provider, dataset, key, prev) == data:
                    return prev                              # only a verified intact copy is reusable
            except (OSError, StoreError):
                pass                                         # preserve the damaged/missing version; publish a new one
        # a repeated "not published" is recorded again, so the newer check time is known
        version = 1 if prev is None else prev.get("version", 1) + 1
        fname = key if version == 1 else "%s.v%d" % (key, version)
        meta = {"provider": provider, "dataset": dataset, "key": key, "file": fname if status == STATUS_OK else None,
                "url": url, "retrieved_at": (retrieved_at or _dt.datetime.now(_dt.timezone.utc)).isoformat(),
                "status": status, "sha256": sha, "bytes": len(data) if status == STATUS_OK else 0,
                "version": version}
        meta.update(extra or {})
        if status == STATUS_OK:
            target = d / fname
            if target.exists():
                # no meta for it: a run died after writing the data and before its meta (the meta is always written
                # second). Same bytes: adopt the file. Different bytes: quarantine it and store the new download.
                if hashlib.sha256(target.read_bytes()).hexdigest() != sha:
                    q = d / "quarantine"
                    q.mkdir(exist_ok=True)
                    os.replace(target, q / ("%s.%s" % (fname, _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f"))))
                    publish_bytes(target, data)
            else:
                publish_bytes(target, data)
        publish_text(d / (fname + ".meta.json"), json.dumps(meta, indent=1))
        return meta

    def keys(self, provider, dataset):
        d = self.root / provider / dataset
        if not d.exists():
            return []
        return sorted({json.loads(p.read_text(encoding="utf-8"))["key"] for p in d.glob("*.meta.json")})
