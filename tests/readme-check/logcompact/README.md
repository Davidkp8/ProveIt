# logcompact

Shrinks web server logs by storing each address, path and browser once. Nothing is lost: `expand` returns
the original lines.

## Results

On 50,000 generated log lines, the size goes from 6.4 MB to 1.1 MB, 5.6 times smaller. The benchmark also
checks that expanding gives back exactly the same lines.

On a month of real logs, 212 million lines, it took 3 h 41 min and the result was 4.9 times smaller. Those
logs contain visitor addresses, so they are not published; the output of that run is in `logs/full_run.txt`.

There are 4 tests.

## Run it

    python benchmark.py
    python -m unittest

Python 3.9 or later, no dependencies.
