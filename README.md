# ProveIt

Claude Code skills for checking your work before you hand it in or publish it.

| Skill | What it does |
| --- | --- |
| [`leakage-check`](plugins/proveit/skills/leakage-check/SKILL.md) | Checks whether a model's score would hold on new data: leakage, wrong splits, tuning on the test set, unfair baselines |
| [`readme-check`](plugins/proveit/skills/readme-check/SKILL.md) | Traces every figure in a README to the run that produced it, and runs it again when it can |
| [`latex-docker`](plugins/proveit/skills/latex-docker/SKILL.md) | Builds the PDF of a `.tex` file without installing LaTeX, fixes what the log reports and looks at the figures |

The first two only review and report, unless you ask for a fix. `latex-docker` corrects the `.tex` when the
build needs it, and tells you what it changed.

## Install

In Claude Code, run these one at a time:

```text
/plugin marketplace add Davidkp8/ProveIt
```

```text
/plugin install proveit@proveit
```

## Use

Ask in your own words:

- "The AUC jumped from 0.50 to 0.85. Is the evaluation OK?"
- "I am publishing this repository tomorrow. Are the numbers in the README right?"
- "I have to hand in report.tex today. Can you get me the PDF?"

Or call a skill directly, for example `/proveit:leakage-check train.py`.

## Requirements

- `leakage-check` and `readme-check` use a small Python 3 script each, with no dependencies.
- `latex-docker` needs Bash (Git Bash on Windows) and Docker with the `texlive/texlive:latest-medium` image,
  about 3 GB on disk. Claude asks before downloading it.

## What the scripts do

- `split_overlap.py` compares a train and a test CSV and counts repeated rows, shared groups and
  overlapping dates. It only reads.
- `list_figures.py` lists the lines of a Markdown file that contain figures. It only reads.
- `latex.sh` runs TeX Live in a container with no network and your project mounted read-only. It writes the
  PDF next to the `.tex`, replacing an earlier one, and leaves the auxiliary files in a temporary folder.

To check a result, the first two skills may also run your project's own code. They tell Claude to read it
first, and to ask before anything long, paid or with effects outside the project.

## Do they help?

Less than I expected. I gave Claude six small invented projects, with and without the skill, once for each
combination. Some had problems planted on purpose and others were sound. They are in [`tests`](tests).

| Project | Model | With the skill | Without it |
| --- | --- | --- | --- |
| Hospital model, 6 problems | Opus | 6 found | 6 found |
| | Haiku | 6 found | 5 found |
| Bakery forecast, sound | Opus, Haiku | Accepted | Accepted |
| README with 8 wrong or unsupported claims | Opus | 8 found | 8 found |
| | Haiku | 8 found | 8 found |
| README with correct figures | Opus, Haiku | Accepted | Accepted |
| LaTeX report, 5 problems | Opus | 5 fixed | 5 fixed |
| LaTeX thesis, 3 problems | Opus | 2 fixed, 1 reported | 3 reported, but the PDF still had a legend covering the curves |

- **`leakage-check` and `readme-check` did not make Claude more accurate** in these projects. They give a
  fixed order of work and a report with the same structure every time.
- In the README with correct figures, Haiku without the skill also noticed an exaggerated sentence that it
  missed with the skill.
- **`latex-docker` helped a little:** in the thesis, it finished the fixes instead of leaving them to the
  user.

I wrote the skills, the projects and the marking, so take this as a first look and not as a benchmark. The
projects were small and easy to read in full. I have not measured whether Claude picks each skill at the
right moment, and `latex-docker` has only been run on Windows.

## Licence

[MIT](LICENSE)
