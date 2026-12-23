import numpy as np
import pandas as pd

VALID_START, TEST_START = "2023-07-01", "2024-01-01"


def features(df):
    out = pd.DataFrame(index=df.index)
    for lag in (1, 7, 14):
        out[f"lag_{lag}"] = df["units"].shift(lag)
    out["mean_7"] = df["units"].shift(1).rolling(7).mean()
    out["mean_28"] = df["units"].shift(1).rolling(28).mean()
    out["promo"] = df["promo"]
    out["promo_yesterday"] = df["promo"].shift(1)
    for day in range(6):
        out[f"dow_{day}"] = (df["date"].dt.dayofweek == day).astype(int)
    return out


class Ridge:
    def __init__(self, alpha):
        self.alpha = alpha

    def fit(self, X, y):
        self.mean, self.std, self.offset = X.mean(0), X.std(0), y.mean()
        Z = (X - self.mean) / self.std
        self.w = np.linalg.solve(Z.T @ Z + self.alpha * np.eye(Z.shape[1]), Z.T @ (y - self.offset))
        return self

    def predict(self, X):
        return (X - self.mean) / self.std @ self.w + self.offset


def mae(y, p):
    return np.abs(y - p).mean()


def main():
    df = pd.read_csv("data/sales.csv", parse_dates=["date"])
    X = features(df)
    keep = X.notna().all(axis=1)
    X, y, date = X[keep].to_numpy(float), df.loc[keep, "units"].to_numpy(float), df.loc[keep, "date"]
    last_week = df["units"].shift(7)[keep].to_numpy(float)

    train = (date < VALID_START).to_numpy()
    valid = ((date >= VALID_START) & (date < TEST_START)).to_numpy()
    test = (date >= TEST_START).to_numpy()

    scores = {a: mae(y[valid], Ridge(a).fit(X[train], y[train]).predict(X[valid])) for a in (0.1, 1, 10, 100)}
    alpha = min(scores, key=scores.get)
    model = Ridge(alpha).fit(X[train | valid], y[train | valid])
    pred = model.predict(X[test])

    print(f"alpha chosen on validation: {alpha}")
    print(f"test days: {test.sum()}")
    print(f"same day last week  MAE: {mae(y[test], last_week[test]):.1f}")
    print(f"ridge               MAE: {mae(y[test], pred):.1f}")
    print(f"ridge               R2:  {1 - ((y[test] - pred) ** 2).sum() / ((y[test] - y[test].mean()) ** 2).sum():.3f}")


if __name__ == "__main__":
    main()
