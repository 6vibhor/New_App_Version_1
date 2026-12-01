"""Pure-Python / PyArrow-compatible LanceDB fallback engine for offline environments without native lancedb wheels."""

from __future__ import annotations

import base64
import json
import math
import re
from pathlib import Path
from typing import Any

try:
    import pyarrow as pa
except ImportError:
    class _CompatPaField:
        def __init__(self, name, typ, nullable=True):
            self.name = name
            self.type = typ
            self.nullable = nullable
    class _CompatPaSchema(list):
        @property
        def names(self):
            return [f.name for f in self]
    class _CompatPa:
        Schema = _CompatPaSchema
        @staticmethod
        def schema(fields):
            return _CompatPaSchema(fields)
        @staticmethod
        def field(name, typ, nullable=True):
            return _CompatPaField(name, typ, nullable)
        @staticmethod
        def string(): return "string"
        @staticmethod
        def int32(): return "int32"
        @staticmethod
        def float32(): return "float32"
        @staticmethod
        def list_(typ, size=None): return ("list", typ, size)
    pa = _CompatPa()  # type: ignore[assignment]


_SCHEMA_REGISTRY: dict[tuple[str, str], pa.Schema] = {}
_ROWS_CACHE: dict[tuple[str, str], list[dict[str, Any]]] = {}


class FTS:
    """Compatibility FTS index config object (`from lancedb.index import FTS`)."""

    def __init__(self, **kwargs: Any) -> None:
        self.kwargs = kwargs


class _IndexModule:
    FTS = FTS


index = _IndexModule()


def _encode_json_val(v: Any) -> Any:
    if isinstance(v, (bytes, bytearray)):
        return {"__bytes_b64__": base64.b64encode(bytes(v)).decode("ascii")}
    if isinstance(v, list):
        return [_encode_json_val(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _encode_json_val(val) for k, val in v.items()}
    return v


def _decode_json_val(v: Any) -> Any:
    if isinstance(v, dict):
        if "__bytes_b64__" in v and len(v) == 1:
            return base64.b64decode(v["__bytes_b64__"])
        return {k: _decode_json_val(val) for k, val in v.items()}
    if isinstance(v, list):
        return [_decode_json_val(x) for x in v]
    return v


def _eval_atomic_cond(row: dict[str, Any], cond: str) -> bool:
    c = cond.strip()
    while c.startswith("(") and c.endswith(")"):
        # Only strip outer parens if balanced
        depth = 0
        balanced_outer = True
        for idx, ch in enumerate(c):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0 and idx < len(c) - 1:
                    balanced_outer = False
                    break
        if balanced_outer:
            c = c[1:-1].strip()
        else:
            break

    m_arr = re.fullmatch(r"array_has\(\s*([A-Za-z0-9_]+)\s*,\s*'([^']*)'\s*\)", c)
    if m_arr:
        col, val = m_arr.group(1), m_arr.group(2)
        raw = row.get(col) or []
        tokens: set[str] = set()
        for item in raw:
            for part in str(item).split(","):
                p = part.strip()
                if p:
                    tokens.add(p)
        return val in tokens or val in [str(x) for x in raw]

    m_eq = re.fullmatch(r"([A-Za-z0-9_]+)\s*=\s*'([^']*)'", c)
    if m_eq:
        col, val = m_eq.group(1), m_eq.group(2)
        return str(row.get(col, "")) == val

    m_lt = re.fullmatch(r"([A-Za-z0-9_]+)\s*<\s*'([^']*)'", c)
    if m_lt:
        col, val = m_lt.group(1), m_lt.group(2)
        return str(row.get(col) or "") < val

    m_ge = re.fullmatch(r"([A-Za-z0-9_]+)\s*>=\s*'([^']*)'", c)
    if m_ge:
        col, val = m_ge.group(1), m_ge.group(2)
        return str(row.get(col) or "") >= val

    return True


def _eval_where(row: dict[str, Any], where_clause: str | None) -> bool:
    if not where_clause or not where_clause.strip():
        return True
    # Split top-level AND clauses
    and_parts = re.split(r"\s+AND\s+", where_clause.strip())
    for part in and_parts:
        p = part.strip()
        if p.startswith("(") and p.endswith(")") and " OR " in p:
            inner = p[1:-1].strip()
            or_parts = re.split(r"\s+OR\s+", inner)
            if not any(_eval_atomic_cond(row, op) for op in or_parts):
                return False
        else:
            if not _eval_atomic_cond(row, p):
                return False
    return True


class _CompatSearchQuery:
    def __init__(
        self,
        rows: list[dict[str, Any]],
        query: Any,
        *,
        vector_column_name: str = "vector",
        query_type: str | None = None,
    ) -> None:
        self._rows = rows
        self._query = query
        self._vector_col = vector_column_name
        self._query_type = query_type
        self._limit = 60
        self._where_clause: str | None = None

    def limit(self, n: int) -> _CompatSearchQuery:
        self._limit = max(1, int(n))
        return self

    def where(self, clause: str | None, prefilter: bool = True) -> _CompatSearchQuery:
        self._where_clause = clause
        return self

    def to_list(self) -> list[dict[str, Any]]:
        candidates = [dict(r) for r in self._rows if _eval_where(r, self._where_clause)]
        if not candidates:
            return []

        if self._query_type == "fts" or isinstance(self._query, str):
            q_tokens = [t.lower() for t in re.findall(r"\w+", str(self._query or "")) if t]
            scored: list[tuple[float, int, dict[str, Any]]] = []
            for idx, r in enumerate(candidates):
                hay = f"{r.get('text_bm25', '')} {r.get('markdown_text', '')} {r.get('text_raw', '')}".lower()
                sc = sum(1.0 for tok in q_tokens if tok in hay)
                if sc > 0 or not q_tokens:
                    scored.append((sc, -idx, r))
            scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
            return [x[2] for x in scored[: self._limit]]

        # Vector similarity search
        q_vec = [float(x) for x in (self._query or [])]
        q_norm = math.sqrt(sum(x * x for x in q_vec)) or 1.0

        def _sim(row: dict[str, Any]) -> float:
            v = row.get(self._vector_col) or []
            if not v or not q_vec:
                return 0.0
            n = min(len(v), len(q_vec))
            dot = sum(float(v[i]) * q_vec[i] for i in range(n))
            v_norm = math.sqrt(sum(float(v[i]) * float(v[i]) for i in range(n))) or 1.0
            return dot / (q_norm * v_norm)

        candidates.sort(key=_sim, reverse=True)
        return candidates[: self._limit]


class _CompatLanceTable:
    def __init__(
        self,
        db_dir: Path,
        name: str,
        schema: pa.Schema | None = None,
        initial_rows: list[dict[str, Any]] | None = None,
    ) -> None:
        self.db_dir = db_dir.resolve()
        self.name = name
        self.table_dir = self.db_dir / f"{name}.lance"
        self.data_file = self.table_dir / "data.json"
        key = (str(self.db_dir), name)

        if schema is not None:
            _SCHEMA_REGISTRY[key] = schema
        self.schema: pa.Schema | None = _SCHEMA_REGISTRY.get(key, schema)

        if initial_rows is not None:
            self._rows = [dict(r) for r in initial_rows]
            _ROWS_CACHE[key] = self._rows
            self._persist()
        elif key in _ROWS_CACHE and self.data_file.is_file():
            self._rows = _ROWS_CACHE[key]
        elif self.data_file.is_file():
            try:
                raw = json.loads(self.data_file.read_text(encoding="utf-8"))
                self._rows = [_decode_json_val(r) for r in raw.get("rows", [])]
            except Exception:
                self._rows = []
            _ROWS_CACHE[key] = self._rows
        else:
            self._rows = []
            _ROWS_CACHE[key] = self._rows
            self._persist()

    def _persist(self) -> None:
        self.table_dir.mkdir(parents=True, exist_ok=True)
        payload = {"table": self.name, "rows": [_encode_json_val(r) for r in self._rows]}
        self.data_file.write_text(json.dumps(payload), encoding="utf-8")

    def count_rows(self) -> int:
        return len(self._rows)

    def add(self, records: list[dict[str, Any]] | dict[str, Any]) -> None:
        if isinstance(records, dict):
            records = [records]
        for r in records:
            self._rows.append(dict(r))
        self._persist()

    def delete(self, where_expr: str) -> None:
        self._rows[:] = [r for r in self._rows if not _eval_where(r, where_expr)]
        self._persist()

    def create_index(self, column: str, config: Any = None, replace: bool = True) -> None:
        return None

    def create_fts_index(self, column: str, replace: bool = True, use_tantivy: bool = False) -> None:
        return None

    def optimize(self) -> None:
        return None

    def search(
        self,
        query: Any,
        vector_column_name: str = "vector",
        query_type: str | None = None,
    ) -> _CompatSearchQuery:
        return _CompatSearchQuery(
            self._rows,
            query,
            vector_column_name=vector_column_name,
            query_type=query_type,
        )


class _CompatLanceConnection:
    def __init__(self, uri: str | Path) -> None:
        self.db_dir = Path(uri)
        self.db_dir.mkdir(parents=True, exist_ok=True)

    def list_tables(self) -> list[str]:
        if not self.db_dir.is_dir():
            return []
        names: list[str] = []
        for p in sorted(self.db_dir.iterdir()):
            if p.is_dir() and p.name.endswith(".lance"):
                names.append(p.name[: -len(".lance")])
        return names

    def table_names(self) -> list[str]:
        return self.list_tables()

    def create_table(
        self,
        name: str,
        data: list[dict[str, Any]] | None = None,
        schema: pa.Schema | None = None,
        mode: str = "create",
    ) -> _CompatLanceTable:
        return _CompatLanceTable(
            self.db_dir,
            name,
            schema=schema,
            initial_rows=data if data is not None else [],
        )

    def open_table(self, name: str) -> _CompatLanceTable:
        tdir = self.db_dir / f"{name}.lance"
        if not tdir.is_dir():
            raise ValueError(f"Table '{name}' was not found in {self.db_dir}")
        return _CompatLanceTable(self.db_dir, name)


def connect(uri: str | Path) -> _CompatLanceConnection:
    return _CompatLanceConnection(uri)
