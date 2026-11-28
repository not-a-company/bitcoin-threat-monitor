#!/usr/bin/env python3
"""Writes RULES.md and SOURCES.md from rules.json, so the documents never drift from the rules.

    python3 scripts/render_docs.py          # write both files
    python3 scripts/render_docs.py --check  # exit 1 when either is out of date
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rules_md(rules):
    out = ["# The scoring rules", "", "This file is written from `rules.json` by `scripts/render_docs.py`. Change the rules there.", "",
           f"Every check gets a score from {rules['scale']['min']} to {rules['scale']['max']}. {rules['scale']['meaning']}", "",
           "## The total", "", rules["total"]["method"], "", rules["total"]["floor_rule"], "",
           "| Total | Band | What it means |", "| --- | --- | --- |"]
    for band in rules["total"]["bands"]:
        out.append(f"| {band['from']} to {band['to']} | {band['name']} | {band['meaning']} |")
    out.append("")
    areas = {a["id"]: a["question"] for a in rules["areas"]}
    for area in rules["areas"]:
        out += [f"## {area['question']}", ""]
        for check in [c for c in rules["checks"] if c["area"] == area["id"]]:
            out += [f"### {check['question']}", "", f"`{check['id']}`. {check['figure']['definition']}", "", "| Score | When |", "| --- | --- |"]
            out += [f"| {step['score']} | {step['when']} |" for step in check["ladder"]]
            out.append("")
    return "\n".join(out)


def sources_md(rules):
    out = ["# The sources", "", "This file is written from `rules.json` by `scripts/render_docs.py`. Change the sources there.", "",
           "Every figure on the page comes from one of these. The agent opens them on each run and records which one a reading rests on.", ""]
    for check in rules["checks"]:
        out += [f"## {check['question']}", "", "| Source | What the agent reads there |", "| --- | --- |"]
        for source in check["sources"]:
            name = f"[{source['name']}]({source['url']})" if source["url"] else source["name"]
            out.append(f"| {name} | {source['reads']} |")
        out.append("")
    return "\n".join(out)


def main():
    rules = json.loads((ROOT / "rules.json").read_text())
    wanted = {"RULES.md": rules_md(rules), "SOURCES.md": sources_md(rules)}
    stale = [name for name, text in wanted.items() if not (ROOT / name).exists() or (ROOT / name).read_text() != text]
    if "--check" in sys.argv:
        for name in stale:
            print(f"{name} is out of date. Run scripts/render_docs.py.")
        return 1 if stale else 0
    for name, text in wanted.items():
        (ROOT / name).write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
