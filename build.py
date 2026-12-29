#!/usr/bin/env python3
"""Check data/modules.json, then write index.html and sequencers.csv from it."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = {"user", "partial", "computer"}
CHOICES = {
    "cv": {"always", "optional", "never", "none"},
    "probability": {"none", "step", "global"},
    "repeat": {"fixed", "optional", "never"},
    "gate_length": {"none", "choice", "global", "step"},
    "usage_basis": {"use", "plugin", "new", "none"},
}
FLAGS = ["gates", "poly", "ratchet", "step_length", "slide", "accent", "song", "internal_clock", "phasor_in", "phasor_out"]
LISTS = {
    "voltage_control": {
        "Reset", "Run", "Speed", "Swing", "Length", "Direction", "Step select", "Rotation", "Pattern",
        "Step values", "Transpose", "Scale", "Gate length", "Probability", "Density", "Randomize", "Seed",
        "Record",
    },
    "extra_outputs": {"End of cycle", "Clock", "Step"},
}
COLUMNS = [
    "plugin", "slug", "name", "groups", "summary", "cv", "gates", "steps", "length", "channels",
    "poly", "ratchet", "step_length", "gate_length", "accent", "probability", "slide", "patterns", "song", "internal_clock", "phasor_in", "phasor_out",
    "repeat", "directions", "range", "voltage_control", "extra_outputs", "inputs", "outputs", "menu", "width",
    "used_by", "used_of", "usage", "usage_basis", "notes", "manual",
]


def picture_size(path):
    """Width and height of a lossy WebP file."""
    head = path.read_bytes()[:30]
    assert head[12:16] == b"VP8 ", f"{path}: unexpected picture format"
    return [int.from_bytes(head[i:i + 2], "little") & 0x3FFF for i in (26, 28)]


def check(data):
    seen = set()
    for m in data["modules"]:
        key = (m["plugin"], m["slug"])
        assert key not in seen, f"{key}: duplicate"
        seen.add(key)
        assert m["plugin"] in data["plugins"], f"{key}: unknown plugin"
        assert m["groups"] and set(m["groups"]) <= GROUPS, f"{key}: groups"
        for field, allowed in CHOICES.items():
            assert m[field] in allowed or m[field] is None and field != "usage_basis", f"{key}: {field}"
        for field in FLAGS:
            assert m[field] in (True, False, None), f"{key}: {field}"
        assert m["steps"] is None or m["steps"] > 0 and not m.get("steps_unknown"), f"{key}: steps"
        assert m["channels"] is None or m["channels"] > 0, f"{key}: channels"
        assert m["patterns"] is None or m["patterns"] > 0, f"{key}: patterns"
        for field, allowed in LISTS.items():
            assert set(m[field]) <= allowed, f"{key}: {field}"
        assert m["width"] > 0, f"{key}: width"
        assert 0 <= m["used_by"] <= m["used_of"], f"{key}: used_by"
        assert m["usage"] in range(1, 6) and m["usage_score"] > 0, f"{key}: usage"
        # "layouts" lists [steps, channels] pairs when a module trades one for the other.
        if "layouts" in m:
            assert max(l[0] for l in m["layouts"]) == m["steps"], f"{key}: layouts"
            assert max(l[1] for l in m["layouts"]) == m["channels"], f"{key}: layouts"
        assert not m.get("files") or data["plugins"][m["plugin"]].get("commit"), f"{key}: no commit"
        assert m["notes"] is not None, f"{key}: notes"
        assert all(c in m for c in COLUMNS), f"{key}: missing field"


def check_docs(data):
    """data.html must explain every field and every fixed value in the data."""
    page = (ROOT / "data.html").read_text(encoding="utf-8")
    words = set(re.findall(r"<code>([^<]+)</code>", page))
    used = set(data)
    for entry in [*data["plugins"].values(), *data["modules"]]:
        used |= {k for k in entry if not k.endswith("_note")}
    for values in [GROUPS, *CHOICES.values(), *LISTS.values()]:
        used |= values
    assert used <= words, f"data.html doesn't explain: {sorted(used - words)}"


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
    check_docs(data)
    for m in data["modules"]:
        m["picture"] = picture_size(ROOT / "screenshots" / m["plugin"] / f"{m['slug']}.webp")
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
