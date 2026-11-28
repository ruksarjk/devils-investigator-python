"""Ordinary Least Squares LinearRegression in pure Python."""
import numpy as np


def _to_2d(X):
    if hasattr(X, "values"):
        X = X.values
    if hasattr(X, "tolist"):
        X = X.tolist()
    if not isinstance(X, list) or len(X) == 0:
        raise ValueError("X cannot be empty")
    if not isinstance(X[0], (list, tuple)):
        return [[float(v)] for v in X]
    return [[float(v) for v in row] for row in X]


def _to_1d(y):
    if hasattr(y, "tolist"):
        y = y.tolist()
    return [float(v) for v in y]


def _solve_linear_system(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[pivot] = M[pivot], M[col]
        denom = M[col][col]
        if abs(denom) < 1e-12:
            denom = 1e-12
        for j in range(col, n + 1):
            M[col][j] /= denom
        for r in range(n):
            if r != col:
                factor = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= factor * M[col][j]
    return [M[i][n] for i in range(n)]


class LinearRegression:
    def __init__(self):
        self.coef_ = None
        self.intercept_ = 0.0
        self._fitted = False

    def fit(self, X, y):
        X_mat = _to_2d(X)
        y_vec = _to_1d(y)
        if len(X_mat) != len(y_vec):
            raise ValueError(f"X has {len(X_mat)} samples, but y has {len(y_vec)} samples.")
        n_samples = len(X_mat)
        n_features = len(X_mat[0])
        # Design matrix with intercept column first
        Xd = [[1.0] + row for row in X_mat]
        p = n_features + 1
        XtX = [[sum(Xd[i][r] * Xd[i][c] for i in range(n_samples)) for c in range(p)] for r in range(p)]
        # Tiny ridge term for numerical stability
        for j in range(1, p):
            XtX[j][j] += 1e-9
        Xty = [sum(Xd[i][r] * y_vec[i] for i in range(n_samples)) for r in range(p)]
        theta = _solve_linear_system(XtX, Xty)
        self.intercept_ = theta[0]
        self.coef_ = np.array(theta[1:])
        self._fitted = True
        return self

    def predict(self, X):
        if not self._fitted:
            raise RuntimeError("This LinearRegression model is not fitted yet. Call model.fit(X, y) before predict()!")
        X_mat = _to_2d(X)
        coefs = self.coef_.tolist()
        preds = [
            self.intercept_ + sum(c * val for c, val in zip(coefs, row))
            for row in X_mat
        ]
        return np.array(preds)

    def score(self, X, y):
        y_true = _to_1d(y)
        y_pred = self.predict(X).tolist()
        mean_y = sum(y_true) / len(y_true)
        ss_tot = sum((yt - mean_y) ** 2 for yt in y_true)
        ss_res = sum((yt - yp) ** 2 for yt, yp in zip(y_true, y_pred))
        return 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
