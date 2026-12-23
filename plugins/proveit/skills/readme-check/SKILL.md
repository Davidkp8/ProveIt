---
name: readme-check
description: Checks that the figures and result claims in a README, model card or project report come from a real run that someone else can repeat, tracing each one to the code, data and command that produce it. Use when the user wants to verify README numbers, asks whether documented results are still true or reproducible, or is about to publish a project that reports metrics, benchmarks or counts. Not for writing or restyling a README, proofreading, or checking facts about the outside world.
argument-hint: "[README or report]"
---

# README check

For every figure the document states about the project, find the run that produced it and see whether it still gives that number. Do not edit the document unless the user asks: a mismatch can mean that the text is old or that the code broke, and that is their decision.

## 1. List the figures

```bash
python "${CLAUDE_SKILL_DIR}/scripts/list_figures.py" README.md
```

Use `python3` or `py` if that is the name on the machine. The list exists so that no line is skipped; many entries will not be claims. Read the document too, for claims without digits ("faster than", "state of the art", "all tests pass") and for numbers inside images.

Set aside versions, dates, parameters and install steps. Keep whatever a reader would take as a result: metrics, speeds, sizes, row counts, coverage, comparisons.

## 2. Trace each claim

Look for the source in this order: a command the document gives, a script or notebook that prints the value, a saved result file, a CI log. Then note:

- the exact command, and whether a stranger could run it (data available, dependencies declared, seed fixed)
- whether a saved result is older than the code or data it depends on
- the unrounded value and what it was measured on

A number that appears only in the document, or in a constant somebody typed into a chart script, has no source.

## 3. Run it

Run the commands that are short and local, in a temporary copy if they write files. Ask first when a command needs credentials, a paid service, a large download, a long time, or changes something outside the project. Read a script before running it.

Compare using the precision that is written: 0.8649 supports "0.86" but not "0.87". When results vary between runs, repeat a few times and compare with the range. Speeds depend on the machine, so check that the document names it, and judge the ratio rather than the absolute time.

Check derived figures as arithmetic: "30% faster" and "3x smaller" must follow from their two numbers.

## 4. Report

One row per claim, problems first:

| Status | Meaning |
| --- | --- |
| **Reproduced** | You ran it and got this number |
| **Backed, not run** | A saved result agrees, but you did not run it again |
| **Mismatch** | The source gives another number |
| **No source** | Nothing in the project produces it |

Give the line, the claim, the status, and the command or file with the value obtained. Only write **Reproduced** for something you ran in this session. After the table, name what you did not run and why, and offer the corrected wording for the mismatches.

## Example

| Line | Claim | Status | Evidence |
| --- | --- | --- | --- |
| 12 | "F1 of 0.87" | **Mismatch** | `python evaluate.py` prints 0.8412; `results.json` has 0.8731, saved before the last change to `features.py` |
| 14 | "3x faster than pandas" | **No source** | No benchmark in the repository |
| 9 | "10,000 rows" | **Reproduced** | `python make_data.py` writes 10,000 rows |
| 21 | "trained in 4 h on one GPU" | **Backed, not run** | `logs/train.txt` shows 3 h 52 min |
