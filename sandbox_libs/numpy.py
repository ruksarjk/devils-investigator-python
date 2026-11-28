"""
Lightweight pure-Python NumPy educational implementation.
Automatically used as fallback when compiled numpy is not installed,
allowing learners to write standard `import numpy as np` syntax immediately.
"""
import math


def _is_seq(val):
    return isinstance(val, (list, tuple))


def _flatten(data):
    if isinstance(data, ndarray):
        return _flatten(data._data)
    if _is_seq(data):
        out = []
        for item in data:
            out.extend(_flatten(item))
        return out
    return [data]


def _infer_shape(data):
    if _is_seq(data):
        if len(data) == 0:
            return (0,)
        inner = _infer_shape(data[0])
        return (len(data),) + inner
    return ()


def _deep_copy_data(data):
    if isinstance(data, ndarray):
        return _deep_copy_data(data._data)
    if _is_seq(data):
        return [_deep_copy_data(x) for x in data]
    return data


def _apply_unary(data, fn):
    if _is_seq(data):
        return [_apply_unary(x, fn) for x in data]
    return fn(data)


def _apply_binary(a, b, fn):
    if isinstance(a, ndarray):
        a = a._data
    if isinstance(b, ndarray):
        b = b._data
    if _is_seq(a) and _is_seq(b):
        if len(a) != len(b):
            raise ValueError(f"Operands could not be broadcast together with lengths {len(a)} and {len(b)}")
        return [_apply_binary(x, y, fn) for x, y in zip(a, b)]
    if _is_seq(a):
        return [_apply_binary(x, b, fn) for x in a]
    if _is_seq(b):
        return [_apply_binary(a, y, fn) for y in b]
    return fn(a, b)


def _reshape_flat(flat, shape):
    if len(shape) == 1:
        return list(flat[:shape[0]])
    step = 1
    for dim in shape[1:]:
        step *= dim
    return [_reshape_flat(flat[i * step:(i + 1) * step], shape[1:]) for i in range(shape[0])]


class ndarray:
    def __init__(self, data):
        if isinstance(data, ndarray):
            self._data = _deep_copy_data(data._data)
        elif _is_seq(data):
            self._data = _deep_copy_data(data)
        else:
            self._data = [data]

    @property
    def shape(self):
        return _infer_shape(self._data)

    @property
    def ndim(self):
        return len(self.shape)

    @property
    def size(self):
        return len(_flatten(self._data))

    @property
    def T(self):
        sh = self.shape
        if len(sh) == 2:
            rows, cols = sh
            return ndarray([[self._data[r][c] for r in range(rows)] for c in range(cols)])
        return ndarray(self._data)

    def tolist(self):
        return _deep_copy_data(self._data)

    def flatten(self):
        return ndarray(_flatten(self._data))

    def reshape(self, *shape):
        if len(shape) == 1 and _is_seq(shape[0]):
            shape = tuple(shape[0])
        flat = _flatten(self._data)
        if -1 in shape:
            known = 1
            for s in shape:
                if s != -1:
                    known *= s
            shape = tuple(len(flat) // known if s == -1 else s for s in shape)
        total = 1
        for s in shape:
            total *= s
        if total != len(flat):
            raise ValueError(f"Cannot reshape array of size {len(flat)} into shape {shape}")
        return ndarray(_reshape_flat(flat, shape))

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        for item in self._data:
            yield ndarray(item) if _is_seq(item) else item

    def __getitem__(self, key):
        if isinstance(key, ndarray):
            key = key._data
        # Boolean mask indexing
        if _is_seq(key) and len(key) > 0 and isinstance(key[0], bool):
            if len(key) != len(self._data):
                raise IndexError(f"Boolean index length {len(key)} does not match array length {len(self._data)}")
            filtered = [val for val, keep in zip(self._data, key) if keep]
            return ndarray(filtered)
        # 2D tuple indexing: arr[r, c] or arr[:, 0]
        if isinstance(key, tuple) and len(key) == 2:
            rk, ck = key
            rows = self._data[rk] if isinstance(rk, slice) else [self._data[rk]]
            if isinstance(rk, int):
                val = self._data[rk][ck]
                return ndarray(val) if _is_seq(val) else val
            selected = [r[ck] for r in rows]
            return ndarray(selected)
        # List of integer indices
        if isinstance(key, list) and all(isinstance(k, int) for k in key):
            return ndarray([self._data[k] for k in key])
        res = self._data[key]
        if isinstance(key, slice) or _is_seq(res):
            return ndarray(res)
        return res

    def __setitem__(self, key, value):
        self._data[key] = value

    # Arithmetic
    def __add__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: x + y))

    def __radd__(self, other):
        return ndarray(_apply_binary(other, self, lambda x, y: x + y))

    def __sub__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: x - y))

    def __rsub__(self, other):
        return ndarray(_apply_binary(other, self, lambda x, y: x - y))

    def __mul__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: x * y))

    def __rmul__(self, other):
        return ndarray(_apply_binary(other, self, lambda x, y: x * y))

    def __truediv__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: x / y))

    def __rtruediv__(self, other):
        return ndarray(_apply_binary(other, self, lambda x, y: x / y))

    def __floordiv__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: x // y))

    def __pow__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: x ** y))

    def __neg__(self):
        return ndarray(_apply_unary(self._data, lambda x: -x))

    # Comparisons returning boolean ndarray
    def __gt__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: bool(x > y)))

    def __ge__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: bool(x >= y)))

    def __lt__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: bool(x < y)))

    def __le__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: bool(x <= y)))

    def __eq__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: bool(x == y)))

    def __ne__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: bool(x != y)))

    def __and__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: bool(x) and bool(y)))

    def __or__(self, other):
        return ndarray(_apply_binary(self, other, lambda x, y: bool(x) or bool(y)))

    def __invert__(self):
        return ndarray(_apply_unary(self._data, lambda x: not bool(x)))

    def __matmul__(self, other):
        return dot(self, other)

    # Reductions
    def sum(self, axis=None):
        if axis is None:
            return sum(_flatten(self._data))
        if axis == 0 and self.ndim == 2:
            cols = self.shape[1]
            return ndarray([sum(row[c] for row in self._data) for c in range(cols)])
        if axis == 1 and self.ndim == 2:
            return ndarray([sum(row) for row in self._data])
        return sum(_flatten(self._data))

    def mean(self, axis=None):
        if axis is None:
            flat = _flatten(self._data)
            return sum(flat) / len(flat) if flat else 0.0
        if axis == 0 and self.ndim == 2:
            cols = self.shape[1]
            rows = self.shape[0]
            return ndarray([sum(row[c] for row in self._data) / rows for c in range(cols)])
        if axis == 1 and self.ndim == 2:
            return ndarray([sum(row) / len(row) for row in self._data])
        flat = _flatten(self._data)
        return sum(flat) / len(flat)

    def std(self, ddof=0):
        flat = _flatten(self._data)
        if not flat:
            return 0.0
        m = sum(flat) / len(flat)
        var = sum((x - m) ** 2 for x in flat) / max(1, (len(flat) - ddof))
        return math.sqrt(var)

    def var(self, ddof=0):
        return self.std(ddof=ddof) ** 2

    def min(self):
        import builtins
        return builtins.min(_flatten(self._data))

    def max(self):
        import builtins
        return builtins.max(_flatten(self._data))

    def argmax(self):
        import builtins
        flat = _flatten(self._data)
        return builtins.max(range(len(flat)), key=lambda i: flat[i])

    def argmin(self):
        import builtins
        flat = _flatten(self._data)
        return builtins.min(range(len(flat)), key=lambda i: flat[i])

    def round(self, decimals=0):
        return ndarray(_apply_unary(self._data, lambda x: round(x, decimals) if decimals > 0 else round(x)))

    def dot(self, other):
        return dot(self, other)

    def __repr__(self):
        return f"array({self._data!r})"

    def __str__(self):
        if self.ndim == 2:
            rows = [" [" + ", ".join(_fmt_val(v) for v in row) + "]" for row in self._data]
            return "[" + "\n".join(rows).lstrip() + "]"
        return "[" + " ".join(_fmt_val(v) for v in self._data) + "]"


def _fmt_val(v):
    if isinstance(v, float):
        return f"{v:.4g}" if abs(v) < 1e6 else f"{v:.2e}"
    return str(v)


def array(data):
    return ndarray(data)


def asarray(data):
    return data if isinstance(data, ndarray) else ndarray(data)


def arange(start, stop=None, step=1):
    if stop is None:
        stop = start
        start = 0
    vals = []
    cur = start
    while (step > 0 and cur < stop) or (step < 0 and cur > stop):
        vals.append(cur)
        cur += step
    return ndarray(vals)


def linspace(start, stop, num=50):
    if num <= 1:
        return ndarray([float(start)])
    step = (stop - start) / (num - 1)
    return ndarray([start + i * step for i in range(num)])


def zeros(shape):
    if isinstance(shape, int):
        return ndarray([0.0] * shape)
    return ndarray(_reshape_flat([0.0] * (shape[0] * shape[1]), shape))


def ones(shape):
    if isinstance(shape, int):
        return ndarray([1.0] * shape)
    return ndarray(_reshape_flat([1.0] * (shape[0] * shape[1]), shape))


def mean(a, axis=None):
    return asarray(a).mean(axis=axis)


def sum(a, axis=None):  # noqa: A001
    if isinstance(a, ndarray):
        return a.sum(axis=axis)
    import builtins
    return builtins.sum(_flatten(a))


def std(a, ddof=0):
    return asarray(a).std(ddof=ddof)


def var(a, ddof=0):
    return asarray(a).var(ddof=ddof)


def min(a):  # noqa: A001
    return asarray(a).min()


def max(a):  # noqa: A001
    return asarray(a).max()


def argmax(a):
    return asarray(a).argmax()


def argmin(a):
    return asarray(a).argmin()


def median(a):
    flat = sorted(_flatten(a))
    n = len(flat)
    if n == 0:
        return 0.0
    mid = n // 2
    return float(flat[mid]) if n % 2 == 1 else (flat[mid - 1] + flat[mid]) / 2.0


def round(a, decimals=0):  # noqa: A001
    if isinstance(a, ndarray):
        return a.round(decimals)
    import builtins
    return builtins.round(a, decimals)


def sqrt(a):
    if isinstance(a, (int, float)):
        return math.sqrt(a)
    return ndarray(_apply_unary(asarray(a)._data, math.sqrt))


def exp(a):
    if isinstance(a, (int, float)):
        return math.exp(a)
    return ndarray(_apply_unary(asarray(a)._data, math.exp))


def dot(a, b):
    a_arr = asarray(a)
    b_arr = asarray(b)
    if a_arr.ndim == 1 and b_arr.ndim == 1:
        if len(a_arr) != len(b_arr):
            raise ValueError(f"Shapes ({len(a_arr)},) and ({len(b_arr)},) not aligned for dot product")
        import builtins
        return builtins.sum(x * y for x, y in zip(a_arr._data, b_arr._data))
    if a_arr.ndim == 2 and b_arr.ndim == 1:
        import builtins
        return ndarray([builtins.sum(x * y for x, y in zip(row, b_arr._data)) for row in a_arr._data])
    if a_arr.ndim == 2 and b_arr.ndim == 2:
        import builtins
        rows_a, cols_a = a_arr.shape
        rows_b, cols_b = b_arr.shape
        if cols_a != rows_b:
            raise ValueError(f"Shapes {a_arr.shape} and {b_arr.shape} not aligned")
        return ndarray([
            [builtins.sum(a_arr._data[i][k] * b_arr._data[k][j] for k in range(cols_a)) for j in range(cols_b)]
            for i in range(rows_a)
        ])
    raise ValueError("Unsupported shapes for np.dot")


def where(condition, x, y):
    cond_arr = asarray(condition)
    return ndarray(_apply_binary(cond_arr, ndarray(list(range(cond_arr.size))), lambda c, idx: (
        x[idx] if isinstance(x, (list, ndarray)) else x
    ) if c else (
        y[idx] if isinstance(y, (list, ndarray)) else y
    )))


class _RandomModule:
    def __init__(self):
        import random as _r
        self._r = _r

    def seed(self, s):
        self._r.seed(s)

    def rand(self, n):
        return ndarray([self._r.random() for _ in range(n)])

    def randint(self, low, high=None, size=1):
        if high is None:
            high = low
            low = 0
        if isinstance(size, int):
            return ndarray([self._r.randint(low, high - 1) for _ in range(size)])
        return self._r.randint(low, high - 1)


random = _RandomModule()
pi = math.pi
e = math.e
