"""Evaluation metrics for classification and regression."""


def _as_list(arr):
    return arr.tolist() if hasattr(arr, "tolist") else list(arr)


def accuracy_score(y_true, y_pred):
    yt = _as_list(y_true)
    yp = _as_list(y_pred)
    if not yt:
        return 0.0
    return sum(1 for a, b in zip(yt, yp) if a == b) / len(yt)


def mean_squared_error(y_true, y_pred):
    yt = _as_list(y_true)
    yp = _as_list(y_pred)
    return sum((a - b) ** 2 for a, b in zip(yt, yp)) / len(yt)


def r2_score(y_true, y_pred):
    yt = _as_list(y_true)
    yp = _as_list(y_pred)
    mean_y = sum(yt) / len(yt)
    ss_tot = sum((a - mean_y) ** 2 for a in yt)
    ss_res = sum((a - b) ** 2 for a, b in zip(yt, yp))
    return 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
