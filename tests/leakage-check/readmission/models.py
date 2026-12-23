import numpy as np


def roc_auc(y, score):
    order = np.argsort(score, kind="stable")
    ranks = np.empty(len(score))
    s = np.asarray(score)[order]
    _, inverse, counts = np.unique(s, return_inverse=True, return_counts=True)
    ends = np.cumsum(counts)
    ranks[order] = (ends - (counts - 1) / 2)[inverse]
    pos = np.asarray(y) == 1
    n1, n0 = pos.sum(), (~pos).sum()
    return (ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


class KNN:
    """Distance-weighted nearest neighbours."""

    def __init__(self, k):
        self.k = k

    def fit(self, X, y):
        self.X, self.y = X, y
        return self

    def predict_proba(self, X):
        d = np.sqrt(((X[:, None, :] - self.X[None]) ** 2).sum(-1))
        idx = np.argpartition(d, self.k, axis=1)[:, : self.k]
        w = 1 / (np.take_along_axis(d, idx, 1) + 1e-6)
        return (w * self.y[idx]).sum(1) / w.sum(1)


class Logistic:
    def __init__(self, steps=800, lr=0.3):
        self.steps, self.lr = steps, lr

    def fit(self, X, y):
        X = np.c_[np.ones(len(X)), X]
        self.w = np.zeros(X.shape[1])
        for _ in range(self.steps):
            p = 1 / (1 + np.exp(-X @ self.w))
            self.w -= self.lr * X.T @ (p - y) / len(y)
        return self

    def predict_proba(self, X):
        return 1 / (1 + np.exp(-np.c_[np.ones(len(X)), X] @ self.w))
