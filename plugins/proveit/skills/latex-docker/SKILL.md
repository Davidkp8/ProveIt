---
name: latex-docker
description: Compiles a LaTeX (.tex) document to PDF with a TeX Live Docker container when no LaTeX is installed, fixes what the log reports and looks at the pages with figures. Use when the user wants the PDF of a .tex file, a LaTeX build fails because pdflatex or latexmk is missing, or a .tex that has to be delivered has just been written or changed. Not for math snippets in chat or Markdown, converting Word or Markdown files to PDF, or machines where the project already has a working LaTeX build.
argument-hint: "[file.tex]"
---

# LaTeX with Docker

## 1. Choose how to build

If the project has its own build (a Makefile, a CI job) or `latexmk` is installed, use that. Otherwise use the script below. It needs Bash (Git Bash on Windows) and a running Docker.

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/latex.sh" build path/to/file.tex
```

- `--engine xe` or `--engine lua` if the document uses `fontspec`, `unicode-math` or asks for that engine.
- `--root FOLDER` if it reads files above its own folder, such as `../figures`.
- Allow a few minutes: the first start of the container is slow.

The script runs `latexmk`, which repeats passes and calls BibTeX or Biber as needed. The source is mounted read-only with no network, and auxiliary files go to a temporary folder, so there is nothing to clean up. Only the PDF is written next to the `.tex`, replacing an earlier one.

If the image is missing, the script stops. Tell the user that it is a download of several GB and ask before pulling it. If Docker is not running, ask them to start it.

## 2. Fix what the log reports

Correct the `.tex` and build again until there are no errors, undefined references or missing characters. Start with the first error, since later ones are often a consequence. Change only what the build needs, not the wording.

| Message | Usual cause and fix |
| --- | --- |
| `Undefined control sequence` | Missing package or a typo |
| `File ... not found` | Wrong path, or `--root` needed. A missing `.sty` means that the image lacks the package: tell the user, `LATEX_IMAGE` can point to a fuller one |
| `Citation` or `Reference ... undefined` | The key does not exist. Do not invent an entry; ask for the source |
| `Token not allowed in a PDF string` | Math in a heading: `\texorpdfstring{$x^2$}{x squared}` |
| `Missing character` | The font lacks the symbol: use a command for it, or another engine |
| `Overfull \hbox` above 10pt | Something sticks out of the margin: split the formula, resize the table, or let the text break |
| `Overfull \hbox` below 10pt | Barely visible: leave it and mention it |

## 3. Look at the figures

Overlapping labels, arrows that stop short and cut-off tables give no warning. Turn the pages that have figures, wide tables or fixes of yours into images and look at them:

```bash
bash "${CLAUDE_SKILL_DIR}/scripts/latex.sh" pages path/to/file.pdf 3 4
```

The page number is the position in the PDF, which may differ from the printed one. There is no need to look at pages of plain text.

## 4. Report

Say where the PDF is and how many pages it has, what you changed in the `.tex` and why, which pages you looked at, and which warnings remain.

## Example

> `thesis.pdf` is ready, 42 pages. I added `\usepackage{booktabs}`, which the tables needed, and split the equation on page 17, which ran 38pt into the margin. I looked at pages 9 and 17; the diagram on page 9 had two labels overlapping, now moved apart. One 3pt overfull line remains on page 30, not noticeable.
