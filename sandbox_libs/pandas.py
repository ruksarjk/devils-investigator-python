"""
Lightweight pure-Python Pandas educational implementation.
Supports DataFrame, Series, read_csv, boolean filtering, column math,
groupby aggregations, describe, sort_values, and interactive chart plotting!
"""
import csv
import math
import os

_CAPTURED_PLOTS = []


def _reset_captured_plots():
    _CAPTURED_PLOTS.clear()


def _get_captured_plots():
    return list(_CAPTURED_PLOTS)


def _parse_scalar(val):
    if not isinstance(val, str):
        return val
    s = val.strip()
    if s == "":
        return None
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        return s


class _StringMethods:
    def __init__(self, series):
        self._s = series

    def lower(self):
        return Series([str(v).lower() if v is not None else None for v in self._s._values], name=self._s.name, index=self._s.index)

    def upper(self):
        return Series([str(v).upper() if v is not None else None for v in self._s._values], name=self._s.name, index=self._s.index)

    def contains(self, pat, case=True):
        if not case:
            pat = pat.lower()
            return Series([(pat in str(v).lower()) if v is not None else False for v in self._s._values], name=self._s.name, index=self._s.index)
        return Series([(pat in str(v)) if v is not None else False for v in self._s._values], name=self._s.name, index=self._s.index)


class _ILocSeries:
    def __init__(self, series):
        self._s = series

    def __getitem__(self, idx):
        if isinstance(idx, slice):
            return Series(self._s._values[idx], name=self._s.name, index=self._s.index[idx])
        return self._s._values[idx]


class Series:
    def __init__(self, data, name=None, index=None):
        if isinstance(data, Series):
            self._values = list(data._values)
            self.name = name if name is not None else data.name
            self.index = list(index) if index is not None else list(data.index)
        elif isinstance(data, dict):
            self.index = list(data.keys())
            self._values = list(data.values())
            self.name = name
        else:
            self._values = list(data)
            self.name = name
            self.index = list(index) if index is not None else list(range(len(self._values)))

    @property
    def values(self):
        import numpy as np
        return np.array(self._values)

    @property
    def shape(self):
        return (len(self._values),)

    @property
    def str(self):
        return _StringMethods(self)

    @property
    def iloc(self):
        return _ILocSeries(self)

    def tolist(self):
        return list(self._values)

    def to_dict(self):
        return dict(zip(self.index, self._values))

    def head(self, n=5):
        return Series(self._values[:n], name=self.name, index=self.index[:n])

    def tail(self, n=5):
        return Series(self._values[-n:], name=self.name, index=self.index[-n:])

    def __len__(self):
        return len(self._values)

    def __iter__(self):
        return iter(self._values)

    def __getitem__(self, key):
        if isinstance(key, Series):
            key = key._values
        if isinstance(key, list) and len(key) > 0 and isinstance(key[0], bool):
            vals = [v for v, k in zip(self._values, key) if k]
            idxs = [i for i, k in zip(self.index, key) if k]
            return Series(vals, name=self.name, index=idxs)
        if isinstance(key, slice):
            return Series(self._values[key], name=self.name, index=self.index[key])
        if key in self.index:
            pos = self.index.index(key)
            return self._values[pos]
        if isinstance(key, int):
            return self._values[key]
        raise KeyError(key)

    def _binop(self, other, fn):
        if isinstance(other, Series):
            return Series([fn(a, b) for a, b in zip(self._values, other._values)], name=self.name, index=self.index)
        return Series([fn(a, other) for a in self._values], name=self.name, index=self.index)

    def __add__(self, other):
        return self._binop(other, lambda a, b: a + b)

    def __radd__(self, other):
        return self._binop(other, lambda a, b: b + a)

    def __sub__(self, other):
        return self._binop(other, lambda a, b: a - b)

    def __rsub__(self, other):
        return self._binop(other, lambda a, b: b - a)

    def __mul__(self, other):
        return self._binop(other, lambda a, b: a * b)

    def __rmul__(self, other):
        return self._binop(other, lambda a, b: b * a)

    def __truediv__(self, other):
        return self._binop(other, lambda a, b: a / b)

    def __rtruediv__(self, other):
        return self._binop(other, lambda a, b: b / a)

    def __pow__(self, other):
        return self._binop(other, lambda a, b: a ** b)

    def __gt__(self, other):
        return self._binop(other, lambda a, b: bool(a > b) if a is not None else False)

    def __ge__(self, other):
        return self._binop(other, lambda a, b: bool(a >= b) if a is not None else False)

    def __lt__(self, other):
        return self._binop(other, lambda a, b: bool(a < b) if a is not None else False)

    def __le__(self, other):
        return self._binop(other, lambda a, b: bool(a <= b) if a is not None else False)

    def __eq__(self, other):
        return self._binop(other, lambda a, b: bool(a == b))

    def __ne__(self, other):
        return self._binop(other, lambda a, b: bool(a != b))

    def __and__(self, other):
        return self._binop(other, lambda a, b: bool(a) and bool(b))

    def __or__(self, other):
        return self._binop(other, lambda a, b: bool(a) or bool(b))

    def __invert__(self):
        return Series([not bool(v) for v in self._values], name=self.name, index=self.index)

    def _nums(self):
        return [v for v in self._values if isinstance(v, (int, float)) and not isinstance(v, bool)]

    def sum(self):
        nums = self._nums()
        return sum(nums)

    def mean(self):
        nums = self._nums()
        return sum(nums) / len(nums) if nums else 0.0

    def median(self):
        nums = sorted(self._nums())
        if not nums:
            return 0.0
        mid = len(nums) // 2
        return float(nums[mid]) if len(nums) % 2 == 1 else (nums[mid - 1] + nums[mid]) / 2.0

    def std(self):
        nums = self._nums()
        if len(nums) < 2:
            return 0.0
        m = sum(nums) / len(nums)
        return math.sqrt(sum((x - m) ** 2 for x in nums) / (len(nums) - 1))

    def min(self):
        nums = self._nums()
        return min(nums) if nums else min(self._values)

    def max(self):
        nums = self._nums()
        return max(nums) if nums else max(self._values)

    def count(self):
        return sum(1 for v in self._values if v is not None)

    def round(self, decimals=2):
        return Series([round(v, decimals) if isinstance(v, float) else v for v in self._values], name=self.name, index=self.index)

    def unique(self):
        seen = []
        for v in self._values:
            if v not in seen:
                seen.append(v)
        return seen

    def value_counts(self):
        counts = {}
        for v in self._values:
            counts[v] = counts.get(v, 0) + 1
        sorted_items = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
        return Series([kv[1] for kv in sorted_items], name=self.name, index=[kv[0] for kv in sorted_items])

    def sort_values(self, ascending=True):
        pairs = sorted(zip(self.index, self._values), key=lambda kv: kv[1], reverse=not ascending)
        return Series([kv[1] for kv in pairs], name=self.name, index=[kv[0] for kv in pairs])

    def plot(self, kind="bar", title=None):
        _CAPTURED_PLOTS.append({
            "kind": kind,
            "title": title or (f"{self.name}" if self.name else "Series Plot"),
            "labels": [str(i) for i in self.index],
            "series": [{"name": self.name or "value", "values": [float(v) if isinstance(v, (int, float)) else 0 for v in self._values]}]
        })
        return self

    def __repr__(self):
        lines = []
        for idx, val in zip(self.index, self._values):
            v_str = f"{val:.2f}" if isinstance(val, float) else str(val)
            lines.append(f"{idx:<14} {v_str}")
        if self.name:
            lines.append(f"Name: {self.name}, Length: {len(self._values)}")
        return "\n".join(lines)


class _GroupBySeries:
    def __init__(self, groups, col_name):
        self._groups = groups
        self._col = col_name

    def _agg(self, fn):
        idx = []
        vals = []
        for key, rows in self._groups.items():
            s = Series([r[self._col] for r in rows], name=self._col)
            idx.append(key)
            vals.append(fn(s))
        return Series(vals, name=self._col, index=idx)

    def mean(self):
        return self._agg(lambda s: s.mean())

    def sum(self):
        return self._agg(lambda s: s.sum())

    def count(self):
        return self._agg(lambda s: s.count())

    def max(self):
        return self._agg(lambda s: s.max())

    def min(self):
        return self._agg(lambda s: s.min())

    def median(self):
        return self._agg(lambda s: s.median())


class _GroupByDataFrame:
    def __init__(self, df, by_col):
        self._df = df
        self._by = by_col
        self._groups = {}
        for row in df._rows:
            k = row[by_col]
            self._groups.setdefault(k, []).append(row)

    def __getitem__(self, col):
        if col not in self._df.columns:
            raise KeyError(f"Column '{col}' not found in DataFrame. Available columns: {self._df.columns}")
        return _GroupBySeries(self._groups, col)

    def _agg_numeric(self, method_name):
        num_cols = [
            c for c in self._df.columns
            if c != self._by and any(isinstance(r[c], (int, float)) and not isinstance(r[c], bool) for r in self._df._rows)
        ]
        out_rows = []
        idx = []
        for key, rows in self._groups.items():
            idx.append(key)
            row_dict = {self._by: key}
            for c in num_cols:
                s = Series([r[c] for r in rows], name=c)
                row_dict[c] = getattr(s, method_name)()
            out_rows.append(row_dict)
        return DataFrame(out_rows, index=idx)

    def mean(self):
        return self._agg_numeric("mean")

    def sum(self):
        return self._agg_numeric("sum")

    def count(self):
        return self._agg_numeric("count")


class _ILocDataFrame:
    def __init__(self, df):
        self._df = df

    def __getitem__(self, key):
        if isinstance(key, slice):
            return DataFrame([dict(r) for r in self._df._rows[key]], columns=self._df.columns)
        if isinstance(key, int):
            row = self._df._rows[key]
            return Series([row[c] for c in self._df.columns], index=self._df.columns)
        raise IndexError("Unsupported iloc key")


class DataFrame:
    def __init__(self, data=None, columns=None, index=None):
        self._rows = []
        self._columns = []
        if data is None:
            if columns:
                self._columns = list(columns)
        elif isinstance(data, DataFrame):
            self._columns = list(columns) if columns else list(data._columns)
            self._rows = [{c: r.get(c) for c in self._columns} for r in data._rows]
        elif isinstance(data, dict):
            self._columns = list(columns) if columns else list(data.keys())
            col_lists = {k: (v.tolist() if hasattr(v, "tolist") else list(v)) for k, v in data.items()}
            n = max((len(v) for v in col_lists.values()), default=0)
            for i in range(n):
                self._rows.append({c: col_lists[c][i] if i < len(col_lists.get(c, [])) else None for c in self._columns})
        elif isinstance(data, list):
            if len(data) == 0:
                self._columns = list(columns) if columns else []
            elif isinstance(data[0], dict):
                if columns:
                    self._columns = list(columns)
                else:
                    seen = []
                    for r in data:
                        for k in r.keys():
                            if k not in seen:
                                seen.append(k)
                    self._columns = seen
                self._rows = [{c: r.get(c) for c in self._columns} for r in data]
            elif isinstance(data[0], (list, tuple)):
                ncols = len(data[0])
                self._columns = list(columns) if columns else [f"col_{i}" for i in range(ncols)]
                self._rows = [dict(zip(self._columns, r)) for r in data]
        self.index = list(index) if index is not None else list(range(len(self._rows)))

    @property
    def columns(self):
        return list(self._columns)

    @property
    def shape(self):
        return (len(self._rows), len(self._columns))

    @property
    def values(self):
        import numpy as np
        return np.array([[r[c] for c in self._columns] for r in self._rows])

    @property
    def iloc(self):
        return _ILocDataFrame(self)

    def __len__(self):
        return len(self._rows)

    def head(self, n=5):
        return DataFrame([dict(r) for r in self._rows[:n]], columns=self._columns, index=self.index[:n])

    def tail(self, n=5):
        return DataFrame([dict(r) for r in self._rows[-n:]], columns=self._columns, index=self.index[-n:])

    def copy(self):
        return DataFrame([dict(r) for r in self._rows], columns=self._columns, index=self.index)

    def __getitem__(self, key):
        # Single column -> Series
        if isinstance(key, str):
            if key not in self._columns:
                raise KeyError(f"Column '{key}' not found. Available columns: {self._columns}")
            return Series([r[key] for r in self._rows], name=key, index=self.index)
        # Boolean mask -> Filtered DataFrame
        if isinstance(key, Series):
            mask = key._values
            rows = [dict(r) for r, keep in zip(self._rows, mask) if keep]
            idxs = [i for i, keep in zip(self.index, mask) if keep]
            return DataFrame(rows, columns=self._columns, index=idxs)
        if hasattr(key, "tolist"):
            key = key.tolist()
        if isinstance(key, list):
            if len(key) > 0 and isinstance(key[0], bool):
                rows = [dict(r) for r, keep in zip(self._rows, key) if keep]
                idxs = [i for i, keep in zip(self.index, key) if keep]
                return DataFrame(rows, columns=self._columns, index=idxs)
            # Multiple columns -> DataFrame
            for col in key:
                if col not in self._columns:
                    raise KeyError(f"Column '{col}' not found. Available columns: {self._columns}")
            return DataFrame([{c: r[c] for c in key} for r in self._rows], columns=key, index=self.index)
        if isinstance(key, slice):
            return DataFrame([dict(r) for r in self._rows[key]], columns=self._columns, index=self.index[key])
        raise KeyError(f"Invalid key: {key!r}")

    def __setitem__(self, col, value):
        if col not in self._columns:
            self._columns.append(col)
        if isinstance(value, Series):
            vals = value._values
        elif hasattr(value, "tolist"):
            vals = value.tolist()
        elif isinstance(value, (list, tuple)):
            vals = list(value)
        else:
            vals = [value] * len(self._rows)
        if len(vals) != len(self._rows):
            raise ValueError(f"Length of values ({len(vals)}) does not match length of DataFrame ({len(self._rows)})")
        for row, v in zip(self._rows, vals):
            row[col] = v

    def groupby(self, by):
        if by not in self._columns:
            raise KeyError(f"Column '{by}' not found. Available columns: {self._columns}")
        return _GroupByDataFrame(self, by)

    def sort_values(self, by, ascending=True):
        if by not in self._columns:
            raise KeyError(f"Column '{by}' not found. Available columns: {self._columns}")
        paired = sorted(zip(self.index, self._rows), key=lambda ir: ir[1][by], reverse=not ascending)
        return DataFrame([dict(r) for _, r in paired], columns=self._columns, index=[i for i, _ in paired])

    def drop(self, columns=None):
        if isinstance(columns, str):
            columns = [columns]
        keep_cols = [c for c in self._columns if c not in (columns or [])]
        return DataFrame([{c: r[c] for c in keep_cols} for r in self._rows], columns=keep_cols, index=self.index)

    def describe(self):
        num_cols = [
            c for c in self._columns
            if any(isinstance(r[c], (int, float)) and not isinstance(r[c], bool) for r in self._rows)
        ]
        stats = ["count", "mean", "std", "min", "max"]
        rows = []
        for st in stats:
            row = {"stat": st}
            for c in num_cols:
                s = self[c]
                val = getattr(s, st)()
                row[c] = round(val, 2) if isinstance(val, float) else val
            rows.append(row)
        return DataFrame(rows, columns=["stat"] + num_cols, index=stats)

    def plot(self, x=None, y=None, kind="bar", title=None):
        labels = [str(r[x]) for r in self._rows] if x and x in self._columns else [str(i) for i in self.index]
        if y is None:
            y_cols = [c for c in self._columns if c != x and any(isinstance(r[c], (int, float)) for r in self._rows)][:2]
        elif isinstance(y, str):
            y_cols = [y]
        else:
            y_cols = list(y)
        series_data = []
        for yc in y_cols:
            series_data.append({
                "name": yc,
                "values": [float(r[yc]) if isinstance(r[yc], (int, float)) else 0.0 for r in self._rows]
            })
        _CAPTURED_PLOTS.append({
            "kind": kind,
            "title": title or f"{', '.join(y_cols)} by {x or 'index'}",
            "labels": labels,
            "x_values": [r[x] for r in self._rows] if x and x in self._columns else list(self.index),
            "series": series_data
        })
        return self

    def merge(self, right, on=None, how="inner"):
        return merge(self, right, on=on, how=how)

    def to_preview_dict(self, max_rows=10):
        return {
            "columns": list(self._columns),
            "rows": [
                [round(r[c], 3) if isinstance(r[c], float) else r[c] for c in self._columns]
                for r in self._rows[:max_rows]
            ],
            "total_rows": len(self._rows)
        }

    def __repr__(self):
        if not self._columns:
            return "Empty DataFrame"
        show_rows = self._rows[:12]
        widths = {c: len(str(c)) for c in self._columns}
        formatted = []
        for idx, r in zip(self.index[:12], show_rows):
            f_row = {}
            for c in self._columns:
                v = r[c]
                s = f"{v:.2f}" if isinstance(v, float) else str(v)
                f_row[c] = s
                widths[c] = max(widths[c], len(s))
            formatted.append((idx, f_row))
        idx_w = max((len(str(i)) for i, _ in formatted), default=2)
        header = " " * (idx_w + 2) + "  ".join(f"{c:>{widths[c]}}" for c in self._columns)
        lines = [header]
        for idx, f_row in formatted:
            line = f"{str(idx):>{idx_w}}  " + "  ".join(f"{f_row[c]:>{widths[c]}}" for c in self._columns)
            lines.append(line)
        if len(self._rows) > 12:
            lines.append(f"... ({len(self._rows)} rows x {len(self._columns)} columns)")
        return "\n".join(lines)


def read_csv(filepath):
    candidates = [
        filepath,
        os.path.join(os.getcwd(), filepath),
        os.path.join(os.getcwd(), "datasets", os.path.basename(filepath)),
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datasets", os.path.basename(filepath)),
    ]
    resolved = None
    for path in candidates:
        if os.path.isfile(path):
            resolved = path
            break
    if resolved is None:
        raise FileNotFoundError(f"Could not find CSV file '{filepath}'. Check the filename spelling!")
    with open(resolved, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [{k: _parse_scalar(v) for k, v in row.items()} for row in reader]
        return DataFrame(rows, columns=reader.fieldnames)


def merge(left: DataFrame, right: DataFrame, on=None, how: str = "inner") -> DataFrame:
    if on is None:
        shared = [c for c in left.columns if c in right.columns]
        if not shared:
            raise ValueError("No common columns to merge on; specify `on='column_name'`.")
        keys = shared
    elif isinstance(on, str):
        keys = [on]
    else:
        keys = list(on)

    for k in keys:
        if k not in left.columns:
            raise KeyError(f"Merge key '{k}' not found in left DataFrame ({left.columns})")
        if k not in right.columns:
            raise KeyError(f"Merge key '{k}' not found in right DataFrame ({right.columns})")

    out_cols = list(left.columns) + [c for c in right.columns if c not in left.columns]
    right_Extra = [c for c in right.columns if c not in left.columns]

    lookup = {}
    for r in right._rows:
        k_tuple = tuple(r[k] for k in keys)
        lookup.setdefault(k_tuple, []).append(r)

    merged_rows = []
    for lrow in left._rows:
        k_tuple = tuple(lrow[k] for k in keys)
        matches = lookup.get(k_tuple, [])
        if matches:
            for rrow in matches:
                combined = dict(lrow)
                for rc in right_Extra:
                    combined[rc] = rrow[rc]
                merged_rows.append(combined)
        elif how == "left":
            combined = dict(lrow)
            for rc in right_Extra:
                combined[rc] = None
            merged_rows.append(combined)

    return DataFrame(merged_rows, columns=out_cols)
