import re
from difflib import SequenceMatcher

SUFFIXES = {"en": ["ltd", "inc"], "de": ["gmbh"], "es": ["sl"], "sv": ["ab"]}


def normalise(name):
    name = name.lower()
    name = re.sub(r"[^\w ]", "", name)
    words = [w for w in name.split() if not any(w in s for s in SUFFIXES.values())]
    return " ".join(words)


def similarity(a, b):
    return SequenceMatcher(None, normalise(a), normalise(b), autojunk=False).ratio()
