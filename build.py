#!/usr/bin/env python3
"""Check data/modules.json, then write index.html and sequencers.csv from it."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = {"user", "partial", "computer"}
CHOICES = {
    "cv": {"always", "optional", "never", "none"},
    "probability": {"none", "step", "global"},
    "repeat": {"fixed", "optional", "never"},
}
FLAGS = ["gates", "poly", "ratchet", "step_length", "slide", "song", "internal_clock"]
COLUMNS = [
    "plugin", "slug", "name", "groups", "summary", "cv", "gates", "steps", "channels", "poly",
    "ratchet", "step_length", "probability", "slide", "patterns", "song", "internal_clock",
    "repeat", "directions", "range", "notes",
]


def check(data):
    seen = set()
    for m in data["modules"]:
        key = (m["plugin"], m["slug"])
        assert key not in seen, f"{key}: duplicate"
        seen.add(key)
        assert m["plugin"] in data["plugins"], f"{key}: unknown plugin"
        assert m["groups"] and set(m["groups"]) <= GROUPS, f"{key}: groups"
        for field, allowed in CHOICES.items():
            assert m[field] in allowed, f"{key}: {field}"
        for field in FLAGS:
            assert m[field] in (True, False, None), f"{key}: {field}"
        assert m["steps"] is None or m["steps"] > 0, f"{key}: steps"
        assert m["channels"] > 0 and m["patterns"] > 0, f"{key}: counts"
        # "layouts" lists [steps, channels] pairs when a module trades one for the other.
        if "layouts" in m:
            assert max(l[0] for l in m["layouts"]) == m["steps"], f"{key}: layouts"
            assert max(l[1] for l in m["layouts"]) == m["channels"], f"{key}: layouts"
        assert m.get("files") or m.get("docs"), f"{key}: no source given"
        assert all(c in m for c in COLUMNS), f"{key}: missing field"


def cell(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, list):
        return "; ".join(value)
    return value


def main():
    data = json.loads((ROOT / "data/modules.json").read_text(encoding="utf-8"))
    check(data)
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    page = page.replace("__COUNT__", str(len(data["modules"])))
    page = page.replace("__CHECKED__", data["checked"]).replace("__DATA__", blob)
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    with open(ROOT / "sequencers.csv", "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(COLUMNS)
        out.writerows([cell(m[c]) for c in COLUMNS] for m in data["modules"])
    print(f"Wrote index.html and sequencers.csv ({len(data['modules'])} modules)")


if __name__ == "__main__":
    main()
