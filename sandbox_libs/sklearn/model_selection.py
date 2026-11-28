"""Train-test split utility and evaluation metrics."""
import random
import numpy as np


def train_test_split(X, y, test_size=0.25, random_state=42):
    X_list = X.values.tolist() if hasattr(X, "values") else (X.tolist() if hasattr(X, "tolist") else list(X))
    y_list = y.tolist() if hasattr(y, "tolist") else list(y)
    n = len(X_list)
    indices = list(range(n))
    rng = random.Random(random_state)
    rng.shuffle(indices)
    n_test = max(1, int(round(n * test_size)))
    test_idx = indices[:n_test]
    train_idx = indices[n_test:]
    X_train = np.array([X_list[i] for i in train_idx])
    X_test = np.array([X_list[i] for i in test_idx])
    y_train = np.array([y_list[i] for i in train_idx])
    y_test = np.array([y_list[i] for i in test_idx])
    return X_train, X_test, y_train, y_test
