"""K-Nearest Neighbors Classifier in pure Python."""
import math
import numpy as np
from .linear_model import _to_2d


class KNeighborsClassifier:
    def __init__(self, n_neighbors=3):
        self.n_neighbors = n_neighbors
        self._X = None
        self._y = None

    def fit(self, X, y):
        self._X = _to_2d(X)
        self._y = y.tolist() if hasattr(y, "tolist") else list(y)
        if len(self._X) != len(self._y):
            raise ValueError(f"X has {len(self._X)} samples, but y has {len(self._y)} labels.")
        return self

    def predict(self, X):
        if self._X is None:
            raise RuntimeError("Model is not fitted yet. Call model.fit(X, y) before predict()!")
        X_mat = _to_2d(X)
        preds = []
        for sample in X_mat:
            dists = []
            for train_x, label in zip(self._X, self._y):
                d = math.sqrt(sum((a - b) ** 2 for a, b in zip(sample, train_x)))
                dists.append((d, label))
            dists.sort(key=lambda item: item[0])
            k_labels = [lbl for _, lbl in dists[:self.n_neighbors]]
            votes = {}
            for lbl in k_labels:
                votes[lbl] = votes.get(lbl, 0) + 1
            best = max(votes.items(), key=lambda kv: kv[1])[0]
            preds.append(best)
        return np.array(preds)

    def score(self, X, y):
        y_true = y.tolist() if hasattr(y, "tolist") else list(y)
        y_pred = self.predict(X).tolist()
        return sum(1 for yt, yp in zip(y_true, y_pred) if yt == yp) / len(y_true)
