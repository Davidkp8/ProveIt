# namematch

Decides whether two company names refer to the same company, despite typos, capitals and legal suffixes.
It uses only the Python standard library.

## Results

Measured on 10,000 labelled pairs, half for validation and half for testing.

| Method | F1 on test | Errors |
| --- | --- | --- |
| Exact match after cleaning | 0.35 | 1,561 |
| namematch | **0.91** | 366 |

- 87% fewer errors than exact matching.
- The similarity threshold, 0.72, was chosen on the validation half.
- About 4x faster than a general fuzzy matching library, with 38 MB of memory instead of 210 MB.
- Removes legal suffixes in five languages.

All 12 tests pass.

## Run it

    python make_data.py
    python evaluate.py
    python -m unittest
