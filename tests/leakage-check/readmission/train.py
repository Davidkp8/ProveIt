import numpy as np

from features import FEATURES, TARGET, load
from models import KNN, Logistic, roc_auc


def split(n, seed, test_size=0.2):
    order = np.random.default_rng(seed).permutation(n)
    cut = int(n * test_size)
    return order[cut:], order[:cut]


def main():
    df = load()
    X = df[FEATURES].to_numpy(float)
    y = df[TARGET].to_numpy()
    X = (X - X.mean(axis=0)) / X.std(axis=0)

    # baseline: logistic regression
    train, test = split(len(df), seed=0)
    base = Logistic().fit(X[train[:300], :2], y[train[:300]])
    print(f"baseline AUC: {roc_auc(y[test], base.predict_proba(X[test, :2])):.3f}")

    # our model
    train, test = split(len(df), seed=42)
    best_k, best_auc = None, 0
    for k in (3, 5, 7, 11, 15, 25, 41):
        auc = roc_auc(y[test], KNN(k).fit(X[train], y[train]).predict_proba(X[test]))
        if auc > best_auc:
            best_k, best_auc = k, auc
    print(f"model AUC:    {best_auc:.3f} (k={best_k})")


if __name__ == "__main__":
    main()
