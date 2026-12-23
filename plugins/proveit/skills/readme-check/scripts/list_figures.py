#!/usr/bin/env python3
"""List every line of a Markdown file that contains a figure, so none is skipped.

Reads only, standard library only. Fenced code blocks are listed too, marked "code",
because they often show sample output. Example:
    python list_figures.py README.md
"""
import re
import sys

URL = re.compile(r"\]\([^)]*\)|<https?://[^>]*>|https?://\S+|(?:src|href)=\"[^\"]*\"")
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)[^)]*\)|<img[^>]+src=\"([^\"]+)\"")
MARKER = re.compile(r"^\s*(?:>\s*)*(?:\d+[.)]\s+|#+\s+\d+(?:\.\d+)*[.)]\s+)")
NUMBER = re.compile(r"(?<![\w.])[~≈<>±+\-−]?[$€£]?\d+(?:[.,  ]\d+)*(?:\s?(?:%|[xX×]\b|[a-zA-Zµ€°]{1,3}\b))?")
WORDS = re.compile(r"\b(half|twice|double[ds]?|triple[ds]?|tenfold|(?:two|three|four|five|ten)[ -](?:times|fold)|dozens|hundreds|thousands|millions)\b", re.I)


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8-sig") as handle:
        lines = handle.read().splitlines()
    fence, comment, found = None, False, 0
    for number, line in enumerate(lines, 1):
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if mark and not comment:
            if fence is None:
                fence = mark.group(1)
                continue
            if mark.group(1).startswith(fence):
                fence = None
                continue
        text = line
        if fence is None:
            if comment:
                if "-->" not in text:
                    continue
                text, comment = text.split("-->", 1)[1], False
            text = re.sub(r"<!--.*?-->", "", text)
            if "<!--" in text:
                text, comment = text.split("<!--", 1)[0], True
            for image in IMAGE.finditer(text):
                print(f"{number:>5}  image  {image.group(1) or image.group(2)}")
                found += 1
        clean = MARKER.sub("", URL.sub("] ", text))
        figures = [m.group(0).strip() for m in NUMBER.finditer(clean)] + WORDS.findall(clean)
        if figures:
            print(f"{number:>5}  {'code ' if fence else 'text '}  {' | '.join(figures)}   <- {line.strip()[:160]}")
            found += 1
    print(f"\n{found} lines to classify. Numbers spelled out in other ways are not detected.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
