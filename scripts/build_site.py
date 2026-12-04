#!/usr/bin/env python3
"""Build site/index.html from site/template.html and the JSON in data/ (plus the origins map).

Both datasets are inlined into the page as a JSON <script> block, so the page
stays a single self-contained file that works offline and as a Claude artifact.

Usage:
    python3 scripts/build_site.py          # write site/index.html
    python3 scripts/build_site.py --check  # exit 1 if site/index.html is stale
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "ancestors.json"
RELATIVES = ROOT / "data" / "relatives.json"
TEMPLATE = ROOT / "site" / "template.html"
OUTPUT = ROOT / "site" / "index.html"
PLACEHOLDER = "{{ANCESTORS_JSON}}"
RELATIVES_PLACEHOLDER = "{{RELATIVES_JSON}}"
# Optional extras: placeholder -> file. Each is inlined only if the template uses it.
EXTRAS = {
    "{{DNA_JSON}}": ROOT / "data" / "dna.json",
    "{{ORIGINS_JSON}}": ROOT / "data" / "origins.json",
    "{{MAP_JSON}}": ROOT / "site" / "assets" / "origins-map.json",
}


def inline_json(data):
    """Serialize for a <script type="application/json"> block."""
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # "</" could close the script element early; "<!--" could open an HTML comment.
    return text.replace("</", "<\\/").replace("<!--", "<\\!--")


def check_tree(data):
    """Catch dataset mistakes that would silently break the chart."""
    people = {p["ahnentafel"]: p for p in data["people"]}
    errors = []
    if 1 not in people:
        errors.append("no person with ahnentafel 1")
    for a, p in people.items():
        for key, expected in (("father_ahnentafel", 2 * a), ("mother_ahnentafel", 2 * a + 1)):
            v = p.get(key)
            if v is not None and v != expected:
                errors.append(f"{a}: {key} is {v}, expected {expected}")
            if v is not None and v not in people:
                errors.append(f"{a}: {key} {v} is not in people")
        for key in ("full",):
            if not p.get("name", {}).get(key):
                errors.append(f"{a}: missing name.{key}")
        if "summary" not in p.get("display", {}) or "facts" not in p.get("display", {}):
            errors.append(f"{a}: missing display.summary or display.facts")
    for o in data.get("open_slots", []):
        if o["ahnentafel"] in people:
            errors.append(f"open slot {o['ahnentafel']} is also a person")
    return errors


def build():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    errors = check_tree(data)
    if errors:
        sys.exit("ancestors.json problems:\n  " + "\n  ".join(errors))
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count(PLACEHOLDER) != 1:
        sys.exit(f"{TEMPLATE} must contain {PLACEHOLDER} exactly once")
    html = template.replace(PLACEHOLDER, inline_json(data))
    if RELATIVES_PLACEHOLDER in template:
        relatives = json.loads(RELATIVES.read_text(encoding="utf-8")) if RELATIVES.exists() else None
        html = html.replace(RELATIVES_PLACEHOLDER, inline_json(relatives))
    for ph, path in EXTRAS.items():
        if ph in template:
            extra = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
            html = html.replace(ph, inline_json(extra))
    return html


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if site/index.html is out of date")
    args = ap.parse_args()
    html = build()
    if args.check:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        if current != html:
            sys.exit("site/index.html is out of date. Run: python3 scripts/build_site.py")
        print("site/index.html is up to date")
        return
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
