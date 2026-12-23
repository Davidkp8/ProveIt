"""Shrink web server logs by storing repeated fields once."""
import json


def compact(lines):
    tables, rows = [{}, {}, {}], []
    for line in lines:
        ip, path, agent, status, size = line.rstrip("\n").split("\t")
        ids = [t.setdefault(v, len(t)) for t, v in zip(tables, (ip, path, agent))]
        rows.append([*ids, int(status), int(size)])
    return json.dumps({"tables": [list(t) for t in tables], "rows": rows}, separators=(",", ":"))


def expand(text):
    data = json.loads(text)
    ip, path, agent = data["tables"]
    return [f"{ip[a]}\t{path[b]}\t{agent[c]}\t{s}\t{z}" for a, b, c, s, z in data["rows"]]
