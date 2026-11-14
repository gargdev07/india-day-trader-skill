"""An incremental column cache over the validated day files, so the nightly run reads one new day instead of every day.

processed/cache/<name>.parquet holds the chosen columns (and rows, when a filter is given) of every validated file of a
segment, each row tagged with the file it came from, in file order. Each file is recorded by its name, size and
modification time; validated files are only ever replaced whole (atomic publish), so a changed file has a new
signature. A run reads only the files that are new or changed, drops the rows of files that changed or disappeared,
and returns exactly what reading every file in order would return. The cache is derived data: deleting it only costs
one full read.
"""

import json
from pathlib import Path

from .atomic import publish_parquet

VERSION = "colcache-1"


def _files(root, segment):
    return sorted((Path(root) / "validated" / segment).glob("*.parquet"))


def signatures(files):
    out = {}
    for p in files:
        st = p.stat()
        out[p.stem] = [st.st_size, st.st_mtime_ns]
    return out


def table(root, segment, columns, name, row_filter=None, filter_id="", with_source=False):
    """-> (Arrow table of `columns` from every validated `segment` file in file order, files read this time).

    row_filter(table) -> table is applied to each file before it is cached; filter_id names it, so a different filter
    never reuses rows cached under another one. with_source keeps the "_src" column: the file each row came from."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    files = _files(root, segment)
    sig = signatures(files)
    path = Path(root) / "processed" / "cache" / ("%s.parquet" % name)
    head = {"version": VERSION, "segment": segment, "columns": list(columns), "filter": filter_id}
    cached, old_sig = None, {}
    if path.exists():
        try:
            md = pq.read_metadata(path).metadata or {}
            if json.loads(md.get(b"head", b"{}").decode()) == head:
                old_sig = json.loads(md[b"signatures"].decode())
                cached = pq.read_table(path)
        except Exception:                          # an unreadable cache is rebuilt, never trusted
            cached, old_sig = None, {}
    keep = [s for s in sig if old_sig.get(s) == sig[s]]
    todo = [p for p in files if old_sig.get(p.stem) != sig[p.stem]]
    parts = []
    if cached is not None and keep:
        if len(keep) == len(old_sig):
            parts.append(cached)
        else:
            parts.append(cached.filter(pc.is_in(cached["_src"], value_set=pa.array(keep))))
    for p in todo:
        t = pq.read_table(p, columns=list(columns))
        if row_filter is not None:
            t = row_filter(t)
        parts.append(t.append_column("_src", pa.array([p.stem] * t.num_rows, pa.string())))
    if parts:
        t = pa.concat_tables(parts, promote_options="default")
    else:
        t = pa.table({c: pa.array([], pa.null()) for c in list(columns) + ["_src"]})
    if todo and cached is not None and keep:       # new files normally come last; keep file order whatever happens
        if not all(a.stem > b for a in todo for b in keep[-1:]):
            t = t.take(pc.sort_indices(t, sort_keys=[("_src", "ascending")]))
    if todo or len(keep) != len(old_sig) or cached is None:
        path.parent.mkdir(parents=True, exist_ok=True)
        publish_parquet(t.replace_schema_metadata({"head": json.dumps(head), "signatures": json.dumps(sig)}), path)
    t = t.replace_schema_metadata(None)
    return (t if with_source else t.drop_columns(["_src"])), len(todo)
