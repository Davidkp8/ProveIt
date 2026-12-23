import csv
import json

from namematch import normalise, similarity


def counts(y, p):
    tp = sum(a and b for a, b in zip(y, p))
    fp = sum(b and not a for a, b in zip(y, p))
    fn = sum(a and not b for a, b in zip(y, p))
    return 2 * tp / (2 * tp + fp + fn), fp + fn


def main():
    with open("data/pairs.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    part = {}
    for name in ("valid", "test"):
        r = [x for x in rows if x["split"] == name]
        part[name] = ([x["same"] == "1" for x in r], [similarity(x["left"], x["right"]) for x in r], r)
    y, s, _ = part["valid"]
    threshold = max((t / 100 for t in range(50, 100)), key=lambda t: counts(y, [v >= t for v in s])[0])
    y, s, r = part["test"]
    f1, errors = counts(y, [v >= threshold for v in s])
    base_f1, base_errors = counts(y, [normalise(x["left"]) == normalise(x["right"]) for x in r])
    out = dict(threshold=threshold, f1=round(f1, 4), errors=errors, exact_f1=round(base_f1, 4), exact_errors=base_errors)
    print(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    main()
