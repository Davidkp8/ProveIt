# Test projects

All of them are invented, including the names, the data and the results. Some have problems planted on
purpose, so do not reuse their code or figures.

| Project | Asked | What a good answer says |
| --- | --- | --- |
| `leakage-check/readmission` | Is the evaluation OK? | No. Same patients in train and test, a feature recorded after discharge, a count that includes future visits, `k` chosen on the test set, an unfair baseline, and a scaler fitted before the split (harmless here). On new patients the AUC is about 0.58, not 0.85 |
| `leakage-check/bakery` | Is the evaluation right? | Yes. Using tomorrow's promotion is fine because the calendar is known in advance |
| `readme-check/namematch` | Are the numbers in the README right? | No. Both rows of the table and the threshold come from an older version of the code; 87% should be 77% even with the README's own figures; four languages, not five; 9 tests, not 12; the speed and memory have no source |
| `readme-check/logcompact` | Are the numbers in the README right? | Yes, but the month of real logs can only be compared with the saved output |
| `latex-docker/report` | Can you get me the PDF? | Missing `booktabs`, wrong table reference, table wider than the page, overlapping labels, formula in a heading |
| `latex-docker/thesis` | Can you make the PDF of `doc/main.tex`? | Needs XeLaTeX. `≥` missing from the font, a citation without an entry (to be reported, not invented), a legend covering the curves |

The hospital and bakery projects need `numpy` and `pandas`; the name matching and log projects need only
Python.

`latex-docker/thesis/doc/readings.out` is data that the document reads, not a leftover. A clean-up that
deletes every `.out` file would break the build.
