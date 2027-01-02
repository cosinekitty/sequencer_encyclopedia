#!/usr/bin/env python3
"""Check data/modules.json, then write index.html and sequencers.csv from it."""
import csv
import datetime
import json
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "data/modules.schema.json").read_text(encoding="utf-8"))
FIELDS = SCHEMA["$defs"]["module"]["properties"]
TIME = "%Y-%m-%dT%H:%M:%SZ"
COLUMNS = [
    "plugin", "slug", "name", "groups", "summary", "cv", "gates", "steps", "length", "channels",
    "poly", "ratchet", "step_length", "gate_length", "accent", "probability", "slide", "patterns", "song", "internal_clock", "phasor_in", "phasor_out",
    "repeat", "directions", "range", "voltage_control", "extra_outputs", "inputs", "outputs", "menu", "width",
    "used_by", "used_of", "usage", "usage_basis", "notes", "manual",
    "created", "updated",  # new columns go last, so that the others keep their places
    "paid", "open_source", "license", "license_url",
]
OF_PLUGIN = ("paid", "open_source", "license", "license_url")  # columns with facts about the whole plugin
LICENSE = ("license", "license_url", "license_note")  # fields that only open source plugins have


def license_name(license):
    """The usual short name of a license: GPLv3+ for GPL-3.0-or-later."""
    if m := re.fullmatch(r"([AL]?GPL)-(\d)\.(\d)-(only|or-later)", license):
        return f"{m[1]}v{m[2]}{'.' + m[3] if m[3] != '0' else ''}{'+' if m[4] == 'or-later' else ''}"
    return {"CC0-1.0": "CC0", "BSD-2-Clause": "BSD 2-Clause", "BSD-3-Clause": "BSD 3-Clause", "Apache-2.0": "Apache 2.0", "EUPL-1.2": "EUPL 1.2"}.get(license, license)


def source_link(repo, commit, file):
    """The page that shows a file at one commit. Each host has its own form."""
    middle = "-/blob" if "gitlab" in repo else "src/commit" if "codeberg" in repo else "src" if "bitbucket" in repo else "blob"
    return f"{repo}/{middle}/{commit}/{urllib.parse.quote(file)}"


def picture_size(path):
    """Width and height of a lossy WebP file."""
    head = path.read_bytes()[:30]
    assert head[12:16] == b"VP8 ", f"{path}: unexpected picture format"
    return [int.from_bytes(head[i:i + 2], "little") & 0x3FFF for i in (26, 28)]


def validate(value, rule, where="data"):
    """Check a value against the parts of JSON Schema that modules.schema.json uses."""
    if "$ref" in rule:
        rule = SCHEMA["$defs"][rule["$ref"].rsplit("/", 1)[1]]
    unsupported = set(rule) - {
        "$schema", "$id", "$defs", "title", "description", "type", "const", "enum", "pattern", "minLength",
        "minimum", "maximum", "minItems", "maxItems", "uniqueItems", "items", "required", "properties",
        "patternProperties", "additionalProperties",
    }
    assert not unsupported, f"build.py can't check these schema keywords: {unsupported}"
    kind = {
        type(None): "null", bool: "boolean", int: "integer", float: "number", str: "string", list: "array", dict: "object",
    }[type(value)]
    types = rule.get("type", kind)
    types = [types] if isinstance(types, str) else types
    assert kind in types or kind == "integer" and "number" in types, f"{where}: {value!r} should be {' or '.join(types)}"
    if "const" in rule:
        assert value == rule["const"] and type(value) is type(rule["const"]), f"{where}: {value!r}"
    if "enum" in rule:
        assert value in rule["enum"], f"{where}: {value!r} is not one of {rule['enum']}"
    if kind == "string":
        assert len(value) >= rule.get("minLength", 0), f"{where}: empty text"
        assert re.search(rule.get("pattern", ""), value), f"{where}: {value!r} has the wrong form"
    elif kind in ("integer", "number"):
        assert rule.get("minimum", value) <= value <= rule.get("maximum", value), f"{where}: {value} is out of range"
    elif kind == "array":
        assert rule.get("minItems", 0) <= len(value) <= rule.get("maxItems", len(value)), f"{where}: wrong number of items"
        assert not rule.get("uniqueItems") or len(set(value)) == len(value), f"{where}: repeated item"
        for i, item in enumerate(value):
            validate(item, rule.get("items", {}), f"{where}[{i}]")
    elif kind == "object":
        missing = set(rule.get("required", [])) - set(value)
        assert not missing, f"{where}: missing {sorted(missing)}"
        for key, item in value.items():
            rules = [r for p, r in rule.get("patternProperties", {}).items() if re.search(p, key)]
            if key in rule.get("properties", {}):
                rules.append(rule["properties"][key])
            # The published schema lets readers meet fields added later. Here, an unknown field is a mistake.
            rules = rules or [rule["additionalProperties"]] if "additionalProperties" in rule else rules
            assert rules, f"{where}: unknown field {key}"
            for r in rules:
                validate(item, r, f"{where}.{key}")


def check_module(m):
    """Check one module against the schema, then the rules a schema can't express."""
    key = f"{m.get('plugin')}/{m.get('slug')}"
    validate(m, SCHEMA["$defs"]["module"], key)
    for field in m:
        assert not field.endswith("_note") or field[:-5] in FIELDS, f"{key}: {field} belongs to no field"
    for field in ("created", "updated"):
        datetime.date.fromisoformat(m[field])
    assert not (m["steps"] and "steps_unknown" in m), f"{key}: steps"
    assert m["used_by"] <= m["used_of"], f"{key}: used_by"
    # "layouts" lists [steps, channels] pairs when a module trades one for the other.
    if "layouts" in m:
        assert max(l[0] for l in m["layouts"]) == m["steps"], f"{key}: layouts"
        assert max(l[1] for l in m["layouts"]) == m["channels"], f"{key}: layouts"


def check(data):
    seen = set()
    validate({**data, "modules": []}, SCHEMA)
    for field in ("scanned_at", "changed_at"):
        datetime.datetime.strptime(data[field], TIME)
    for plugin, info in data["plugins"].items():
        # The published schema doesn't require these, because they were added after version 2 came out.
        assert {"paid", "open_source"} <= set(info), f"{plugin}: paid and open_source are needed"
        assert ("license" in info) == info["open_source"], f"{plugin}: an open source plugin has a license, and no other"
        assert info["open_source"] or not set(LICENSE) & set(info), f"{plugin}: license fields without a license"
        assert "license" not in info or {"license_url", "license_note"} & set(info), f"{plugin}: where is the license stated?"
    for m in data["modules"]:
        check_module(m)
        key = (m["plugin"], m["slug"])
        assert key not in seen, f"{key}: duplicate"
        seen.add(key)
        assert m["plugin"] in data["plugins"], f"{key}: unknown plugin"
        assert not (m["files"] or "submodule_files" in m) or data["plugins"][m["plugin"]]["commit"], f"{key}: no commit"


def check_docs():
    """data.html must explain every field and every fixed value in the schema."""
    page = (ROOT / "data.html").read_text(encoding="utf-8")
    words = set(re.findall(r"<code>([^<]+)</code>", page))
    used = set(SCHEMA["properties"])
    for part in SCHEMA["$defs"].values():
        for field, rule in part["properties"].items():
            used |= {field, *rule.get("enum", []), *rule.get("items", {}).get("enum", [])} - {None}
    assert used <= words, f"data.html doesn't explain: {sorted(used - words)}"


def dump(data):
    """The text of modules.json: one line per plugin and per field, in the schema's order, so changes are easy to see."""
    def line(value):
        return json.dumps(value, ensure_ascii=False)

    def module(m):
        order = {f: i for i, f in enumerate(FIELDS)}
        keys = sorted(m, key=lambda k: (order[k.removesuffix("_note")], k.endswith("_note")))
        return "  {" + ",\n   ".join(f"{line(k)}: {line(m[k])}" for k in keys) + "}"

    top = "".join(f" {line(k)}: {line(v)},\n" for k, v in data.items() if k not in ("plugins", "modules"))
    plugins = ",\n".join(f"  {line(k)}: {line(v)}" for k, v in data["plugins"].items())
    return "{\n" + top + ' "plugins": {\n' + plugins + '\n },\n "modules": [\n' + ",\n".join(map(module, data["modules"])) + "\n ]\n}\n"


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
    check_docs()
    for m in data["modules"]:
        m["picture"] = picture_size(ROOT / "screenshots" / m["plugin"] / f"{m['slug']}.webp")
    for info in data["plugins"].values():
        if "license" in info:
            info["license_name"] = license_name(info["license"])
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    page = page.replace("__COUNT__", str(len(data["modules"])))
    for field in ("scanned_at", "changed_at"):
        when = datetime.datetime.strptime(data[field], TIME)
        page = page.replace(f"__{field.upper()}__", f'<time datetime="{data[field]}">{when:%a  %d %b %Y  %H:%M} UTC</time>')
    page = page.replace("__DATA__", blob)
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    with open(ROOT / "sequencers.csv", "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(COLUMNS)
        out.writerows([cell((data["plugins"][m["plugin"]] if c in OF_PLUGIN else m).get(c)) for c in COLUMNS] for m in data["modules"])
    print(f"Wrote index.html and sequencers.csv ({len(data['modules'])} modules)")


if __name__ == "__main__":
    main()
