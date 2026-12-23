#!/usr/bin/env python3
"""Compare a train and a test CSV and report rows or groups present in both.

Reads only, standard library only. Example:
    python split_overlap.py train.csv test.csv --target churn --group customer_id --time date
"""
import argparse
import csv
import hashlib
import sys
from datetime import datetime, timezone


def parse_time(text):
    text = text.strip()
    try:
        return ("number", float(text))
    except ValueError:
        pass
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return ("date", value.timestamp())


def read(path, args, columns=None):
    """Return the columns, the row hashes, the groups and the time values of a file."""
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=args.sep)
        names = reader.fieldnames or []
        wanted = [args.target, *args.group, args.time, *args.ignore]
        missing = [c for c in wanted if c and c not in names]
        if missing:
            sys.exit(f"error: {path} has no column {', '.join(missing)}. Columns: {', '.join(names)}")
        if columns is not None and set(columns) != set(names):
            sys.exit("error: the two files have different columns; compare them on the same ones")
        compared = sorted(c for c in names if c != args.target and c not in args.ignore)
        rows, groups, times, bad_times = [], {c: [] for c in args.group}, [], 0
        for row in reader:
            text = "\x1f".join((row[c] or "").strip() for c in compared)
            rows.append(hashlib.blake2b(text.encode(), digest_size=16).digest())
            for c in args.group:
                groups[c].append((row[c] or "").strip())
            if args.time:
                value = parse_time(row[args.time] or "")
                if value is None:
                    bad_times += 1
                else:
                    times.append((value, row[args.time]))
    return names, compared, rows, groups, times, bad_times


def share(count, total):
    return f"{count} of {total} ({100 * count / total:.1f}%)" if total else "0 of 0"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("train")
    parser.add_argument("test")
    parser.add_argument("--target", help="label column, left out of the row comparison")
    parser.add_argument("--group", action="append", default=[], help="entity column (repeatable)")
    parser.add_argument("--time", help="time column: ISO dates or numbers")
    parser.add_argument("--ignore", action="append", default=[], help="column to leave out, such as a row id (repeatable)")
    parser.add_argument("--sep", default=",")
    args = parser.parse_args()

    names, compared, train, train_groups, train_times, bad_train = read(args.train, args)
    _, _, test, test_groups, test_times, bad_test = read(args.test, args, names)
    if not compared:
        sys.exit("error: no columns left to compare")

    print(f"train rows: {len(train)}   test rows: {len(test)}")
    print(f"columns compared: {', '.join(compared)}")
    seen = set(train)
    print(f"test rows identical to a train row: {share(sum(r in seen for r in test), len(test))}")
    print(f"repeated rows inside train: {len(train) - len(seen)}   inside test: {len(test) - len(set(test))}")
    for column in args.group:
        known = set(train_groups[column]) - {""}
        hits = sum(g in known for g in test_groups[column])
        print(f"test rows whose {column} is also in train: {share(hits, len(test))}")
    if args.time:
        if bad_train or bad_test:
            print(f"unreadable {args.time} values: {bad_train} in train, {bad_test} in test (left out)")
        kinds = {t[0][0] for t in train_times + test_times}
        if not train_times or not test_times or len(kinds) != 1:
            print(f"{args.time}: not comparable; use ISO dates or numbers in both files")
        else:
            last, first = max(train_times), min(test_times)
            print(f"last train {args.time}: {last[1]}   first test {args.time}: {first[1]}")
            early = sum(t[0] <= last[0] for t in test_times)
            print(f"test rows not later than the last train row: {share(early, len(test_times))}")


if __name__ == "__main__":
    main()
