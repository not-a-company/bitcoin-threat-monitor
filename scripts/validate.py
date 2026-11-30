#!/usr/bin/env python3
"""Checks rules.json and data.json. Run it before every commit:

    python3 scripts/validate.py                      # the two files as they stand
    python3 scripts/validate.py --previous old.json  # also: nothing in the past was rewritten

It exits 1 and prints one line per problem. The same checks run on every commit and pull
request (.github/workflows/validate.yml), and the website refuses a file that fails them.
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_KINDS = {"data", "peer_reviewed", "preprint", "official", "press", "other"}
# What a rung outside the count (a confirmed event, such as a break of RSA-2048) may rest on.
# A press report or a post is a claim, and a claim never moves a score.
PROOF_KINDS = {"data", "peer_reviewed", "preprint", "official"}
RUN_STATUSES = {"completed", "incomplete", "failed"}
DATA_KEYS = {"schema_version", "updated_at", "readings", "finds", "history", "runs", "log"}
TEXT_LIMIT = 500
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_time(value):
    if not isinstance(value, str):
        return False
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).tzinfo is not None
    except ValueError:
        return False


def is_date(value):
    if not isinstance(value, str) or not DATE.match(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


# An https address with a real host. The website applies the same shape (BitcoinMonitor::Contract).
HTTPS = re.compile(r"^https://(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*[a-z0-9](?::\d{1,5})?(?:[/?#][^\s<>\"']*)?$", re.I)


def is_url(value):
    return isinstance(value, str) and len(value) <= 600 and HTTPS.match(value) is not None


def is_text(value, limit=TEXT_LIMIT):
    """Plain words only: no markup, so nothing a web page says can end up as code on ours."""
    return isinstance(value, str) and 0 < len(value.strip()) <= limit and "<" not in value and ">" not in value


def is_score(value):
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 10


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def step_for(check, figure):
    """The ladder step a number lands on, or None."""
    for index, step in enumerate(check["ladder"]):
        low, high = (step.get("range") or [None, None])
        if "range" in step and (low is None or figure >= low) and (high is None or figure <= high):
            return index
    return None


def total(scores, rules):
    """The one number: the average, and never below a single check at the floor or above."""
    if not scores:
        return None
    average = sum(scores) / len(scores)
    top = max(scores)
    value = max(average, top) if top >= rules["total"]["floor_from"] else average
    return round(value + 1e-9, 1)


def band(value, rules):
    for entry in rules["total"]["bands"]:
        if value < entry["to"] or entry["to"] == rules["scale"]["max"]:
            return entry["name"]
    return rules["total"]["bands"][-1]["name"]


def check_rules(rules):
    problems = []
    checks = rules.get("checks")
    if not isinstance(checks, list) or len(checks) != 9:
        return ["rules: there must be exactly nine checks"]
    ids = [c.get("id") for c in checks]
    if len(set(ids)) != 9:
        problems.append("rules: check ids must be unique")
    areas = {a["id"] for a in rules.get("areas", [])}
    for check in checks:
        name = check.get("id")
        if check.get("area") not in areas:
            problems.append(f"rules/{name}: unknown area")
        kind = check.get("figure", {}).get("kind")
        if kind not in ("number", "judgment"):
            problems.append(f"rules/{name}: figure.kind must be number or judgment")
        ladder = check.get("ladder") or []
        scores = [s.get("score") for s in ladder]
        if len(ladder) < 2 or not all(is_score(s) for s in scores) or scores != sorted(set(scores)):
            problems.append(f"rules/{name}: the ladder needs rising whole scores from 0 to 10")
        for step in ladder:
            if not is_text(step.get("when", ""), 160):
                problems.append(f"rules/{name}: every step needs its words")
            if kind == "number" and "range" not in step and not step.get("judgment"):
                problems.append(f"rules/{name}: a number check's step needs a range")
        for source in check.get("sources") or []:
            if source.get("url") is not None and not is_url(source["url"]):
                problems.append(f"rules/{name}: a source address must be https")
        if not check.get("sources"):
            problems.append(f"rules/{name}: at least one source")
    return problems


def check_data(data, rules):
    problems = []
    if not isinstance(data, dict) or set(data) != DATA_KEYS:
        return [f"data: the file must hold exactly {sorted(DATA_KEYS)}"]
    by_id = {c["id"]: c for c in rules["checks"]}
    if data["updated_at"] is not None and not is_time(data["updated_at"]):
        problems.append("data: updated_at must be a time with its zone, or null")

    for name, reading in data["readings"].items():
        check = by_id.get(name)
        if check is None:
            problems.append(f"readings/{name}: no such check")
            continue
        step = reading.get("step")
        ladder = check["ladder"]
        if not isinstance(step, int) or isinstance(step, bool) or not 0 <= step < len(ladder):
            problems.append(f"readings/{name}: step must point at a rung of the ladder")
            continue
        if reading.get("score") != ladder[step]["score"]:
            problems.append(f"readings/{name}: the score must be the one its rung gives")
        if check["figure"]["kind"] == "number" and not ladder[step].get("judgment"):
            figure = reading.get("figure")
            if not is_number(figure):
                problems.append(f"readings/{name}: a number check needs its figure")
            elif step_for(check, figure) != step:
                problems.append(f"readings/{name}: the figure {figure} does not land on the rung it claims")
        if check["figure"]["kind"] == "number" and ladder[step].get("judgment"):
            if (data["finds"].get(name) or {}).get("source_kind") not in PROOF_KINDS:
                problems.append(f"readings/{name}: this rung needs a find that rests on published proof. A press report or a post never moves a score")
        for field in ("figure_text", "summary"):
            if not is_text(reading.get(field, "")):
                problems.append(f"readings/{name}: {field} must be plain words")
        if not is_url(reading.get("source_url")):
            problems.append(f"readings/{name}: a reading with no source is refused")
        if not is_time(reading.get("read_at")):
            problems.append(f"readings/{name}: read_at must be a time with its zone")

    for name, find in data["finds"].items():
        if name not in by_id:
            problems.append(f"finds/{name}: no such check")
            continue
        if not is_date(find.get("date")):
            problems.append(f"finds/{name}: date must be YYYY-MM-DD")
        if not is_text(find.get("text", "")):
            problems.append(f"finds/{name}: text must be plain words")
        if not is_url(find.get("source_url")):
            problems.append(f"finds/{name}: a find with no source is refused")
        if find.get("source_kind") not in SOURCE_KINDS:
            problems.append(f"finds/{name}: source_kind must be one of {sorted(SOURCE_KINDS)}")

    for name, points in data["history"].items():
        if name not in by_id:
            problems.append(f"history/{name}: no such check")
            continue
        dates = [p.get("date") for p in points]
        if not all(is_date(d) for d in dates) or dates != sorted(set(dates)):
            problems.append(f"history/{name}: one point a day, oldest first")
        allowed = {s["score"] for s in by_id[name]["ladder"]}
        for point in points:
            if point.get("score") not in allowed:
                problems.append(f"history/{name}: {point.get('date')} holds a score its ladder cannot give")
            if not isinstance(point.get("reconstructed"), bool):
                problems.append(f"history/{name}: every point says whether it was reconstructed")
        reading = data["readings"].get(name)
        if reading and points and points[-1].get("score") != reading.get("score"):
            problems.append(f"history/{name}: the newest point must match today's score")

    run_ids = [r.get("id") for r in data["runs"]]
    if len(run_ids) != len(set(run_ids)):
        problems.append("runs: ids must be unique")
    for run in data["runs"]:
        name = run.get("id")
        if run.get("status") not in RUN_STATUSES:
            problems.append(f"runs/{name}: status must be one of {sorted(RUN_STATUSES)}")
        if not (is_time(run.get("started_at")) and is_time(run.get("finished_at"))) or run["started_at"] > run["finished_at"]:
            problems.append(f"runs/{name}: needs a start and a later finish")
        done = run.get("checks_done")
        if not isinstance(done, int) or not 0 <= done <= 9:
            problems.append(f"runs/{name}: checks_done is 0 to 9")
        opened = run.get("sources_opened")
        if not isinstance(opened, int) or opened < 0:
            problems.append(f"runs/{name}: sources_opened is a count")
        if "note" in run and not is_text(run["note"]):
            problems.append(f"runs/{name}: note must be plain words")

    log_ids = [e.get("id") for e in data["log"]]
    if len(log_ids) != len(set(log_ids)):
        problems.append("log: ids must be unique")
    known = set(log_ids)
    for entry in data["log"]:
        name = entry.get("id")
        if not is_time(entry.get("at")):
            problems.append(f"log/{name}: at must be a time with its zone")
        if entry.get("run") not in run_ids:
            problems.append(f"log/{name}: belongs to no run")
        if entry.get("check") not in by_id:
            problems.append(f"log/{name}: no such check")
        for field in ("did", "found"):
            if not is_text(entry.get(field, "")):
                problems.append(f"log/{name}: {field} must be plain words")
        if entry.get("source_url") is not None and not is_url(entry["source_url"]):
            problems.append(f"log/{name}: a source address must be https")
        for field in ("score_before", "score_after"):
            if entry.get(field) is not None and not is_score(entry[field]):
                problems.append(f"log/{name}: {field} is a whole score or null")
        if "corrects" in entry and (entry["corrects"] not in known or entry["corrects"] == name):
            problems.append(f"log/{name}: corrects must name another entry")
    return problems


def check_past(data, previous):
    """The record only grows: a past entry, run or point is never changed or removed."""
    problems = []
    new_log = {e.get("id"): e for e in data["log"]}
    for entry in previous.get("log", []):
        if new_log.get(entry.get("id")) != entry:
            problems.append(f"log/{entry.get('id')}: a past entry was changed or removed. Add a correction entry.")
    new_runs = {r.get("id"): r for r in data["runs"]}
    for run in previous.get("runs", []):
        if new_runs.get(run.get("id")) != run:
            problems.append(f"runs/{run.get('id')}: a past run was changed or removed")
    for name, points in previous.get("history", {}).items():
        new_points = {p.get("date"): p for p in data["history"].get(name, [])}
        for point in points:
            if new_points.get(point.get("date")) != point:
                problems.append(f"history/{name}: the point of {point.get('date')} was changed or removed")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--rules", default=str(ROOT / "rules.json"))
    parser.add_argument("--data", default=str(ROOT / "data.json"))
    parser.add_argument("--previous", help="the data file as it was before this change")
    args = parser.parse_args(argv)
    try:
        rules = json.loads(Path(args.rules).read_text())
        data = json.loads(Path(args.data).read_text())
    except (OSError, json.JSONDecodeError) as error:
        print(f"cannot read the files: {error}")
        return 1
    problems = check_rules(rules)
    if not problems:
        problems += check_data(data, rules)
    if not problems and args.previous and Path(args.previous).exists() and Path(args.previous).stat().st_size:
        problems += check_past(data, json.loads(Path(args.previous).read_text()))
    for line in problems:
        print(line)
    if not problems:
        scores = [r["score"] for r in data["readings"].values()]
        value = total(scores, rules) if len(scores) == 9 else None
        print("ok" + (f": total {value} ({band(value, rules)})" if value is not None else ": no full set of readings yet"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
