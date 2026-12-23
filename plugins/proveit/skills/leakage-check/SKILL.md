---
name: leakage-check
description: Checks whether a machine learning result can be trusted by looking for data leakage, invalid validation splits, tuning on the test set and unfair baselines in training code, notebooks and datasets. Use when the user asks to review a model's evaluation, says a score looks too good, sees a model do worse in production than in validation, or is about to publish or hand over a metric. Not for improving a model, explaining a metric, fixing training errors, or leaks of memory, secrets or personal data.
argument-hint: "[project folder, script or notebook]"
---

# Leakage check

Decide whether the reported score would hold on data the model has never influenced. Review only: do not edit the project unless the user asks for a fix.

## 1. Establish what the score claims

Before looking for faults, write down:

- **Prediction moment:** what is known when the model is used, and what is being predicted.
- **Unit:** what one row is, and whether several rows share a customer, patient, device, document or session.
- **Use:** new rows of known entities, new entities, or the future. The split has to imitate this.
- **The number:** which metric, on which data, produced by which line of code.

If the prediction moment is not written anywhere and changes the verdict, ask. Otherwise state your assumption.

## 2. Follow the data from loading to the score

Read the code in the order it runs. Check each of these and keep the line that proves it:

| Check | What goes wrong |
| --- | --- |
| Fitted before the split | Scaling, imputation, encoding, feature selection, PCA, vocabulary or oversampling learns from test rows |
| Target in the features | A column computed from the label, or filled in after the outcome (`closed_at`, `refund_amount`) |
| Target encoding | Category averages computed with the row's own label |
| Split does not match use | Random split of time-ordered data, or the same entity on both sides |
| Time windows | Rolling, lag or aggregate features that include the current or later rows; no gap when labels take time to arrive |
| Duplicates | The same or nearly the same row in train and test, including augmented copies |
| Test used to choose | Model, threshold, features, early stopping or the best seed picked with the test score |
| Metric | Accuracy on rare classes, resampled test set, averages that hide small groups, score computed on training rows |
| Baseline | None, or one with less data, less tuning or a different test set; no trivial rule to compare with |
| Noise | One seed or one small test set used to claim a small improvement |

If train and test exist as CSV files, measure the overlap instead of guessing:

```bash
python "${CLAUDE_SKILL_DIR}/scripts/split_overlap.py" train.csv test.csv --target LABEL --group ENTITY --time DATE --ignore ROW_ID
```

Only the two files are required. Use `python3` or `py` if that is the name on the machine. Leave out row ids with `--ignore`, or no duplicate will ever match. It finds exact copies only.

## 3. Prove it when that is cheap

A suspicious line is not yet an inflated score. If the data is available and the run is short, copy the code to a temporary folder, correct one problem at a time and compare the score before and after. Use the same seed and data. Ask first if it needs a long run, a GPU or a paid service.

Fitting a scaler before the split often moves the score very little, while a leaked column or a shared entity can change it completely. Report the measured size, or say it was not measured.

## 4. Report

Start with the verdict: **holds**, **inflated**, or **cannot be confirmed**. Then one entry per problem, most damaging first:

- where it is (`file:line`) and what happens there
- why it affects this use of the model
- effect: measured (before → after) or expected, never mixed up
- the smallest correction

Finish with what you checked and found correct, and what you could not check. If the evaluation is sound, say so; do not pad the list with style remarks or generic advice.

## Example

> **Inflated.** The AUC of 0.94 drops to 0.71 with customers kept apart.
>
> 1. `train.py:41`: `train_test_split` is random, but each customer has about 12 rows. 97% of test rows belong to a customer seen in training. The model is meant for new customers, so it is being tested on people it already knows. Measured: 0.94 → 0.71. Use `GroupShuffleSplit` on `customer_id`.
> 2. `train.py:33`: `StandardScaler` is fitted before the split. Measured: no change to two decimals. Move it into the pipeline anyway.
>
> Correct: the target is not in the features, and the threshold is chosen on validation. Not checked: when `last_contact` is filled in; if it is after cancellation, it is a second leak.
