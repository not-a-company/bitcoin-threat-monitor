# Architecture

Four pieces: the rules, the agent, the data file and the website. Each does one job, and each can be changed or replaced on its own.

```
 sources on the web
        │  read once a day
        ▼
   the agent  ── applies ──▶  rules.json   (the nine checks and their ladders)
        │
        │  writes and commits
        ▼
    data.json  ◀── checked on every commit by scripts/validate.py
        │
        │  read over HTTPS, kept for an hour
        ▼
  notacompany.com  ──▶  the page, its plain-text version and its RSS feed
```

## The rules: `rules.json`

The source of truth for what is measured and how it is scored.

- `checks`: nine entries. Each has an `id`, an `area`, a `question`, a `figure` (what is measured and whether it is a `number` or a `judgment`), a `ladder` and its `sources`.
- `ladder`: rungs in rising order. Each has a `score` and its words in `when`. On a number check a rung also has a `range`, `[low, high]`, both ends included, with `null` for no limit.
- `total`: how the nine combine, the floor rule and the bands.

A number check is scored mechanically: the figure lands on exactly one rung. One rung is the exception: on `keys-cracked`, the rung marked `judgment` has no range. It is set by an event, a confirmed break of RSA-2048, whatever the figure is. The validator accepts it only when the check's find rests on published proof (`data`, `peer_reviewed`, `preprint` or `official`), so a press report or a post can never put a score there. A judgment check is scored against the written criteria of its rungs, and the log entry must say what was found.

**To change it:** edit `rules.json`, run `python3 scripts/render_docs.py` to rewrite RULES.md and SOURCES.md, and see CONTRIBUTING.md for what a rule change must show.

## The agent: `AGENT.md`

A scheduled AI agent with web access. It is a Claude Code routine that starts once a day at 06:30 UTC with AGENT.md as its instructions. It opens the sources, applies the rules, updates `data.json`, runs the validator and commits.

It holds no memory of its own. Everything it knows about yesterday is in `data.json`.

**To change it:** edit AGENT.md. The next run reads the new instructions. To run your own copy, give any capable agent this repository and AGENT.md, with permission to fetch web pages and to commit.

## The data: `data.json`

One file, rewritten by the agent each day. It only grows.

| Key | Holds |
| --- | --- |
| `schema_version` | `1` |
| `updated_at` | When the last run finished |
| `readings` | Today's reading for each check |
| `finds` | The latest find for each check |
| `history` | The score of each check over time |
| `runs` | Every run of the agent |
| `log` | Every entry of the activity log |

### `readings[check]`

| Field | Meaning |
| --- | --- |
| `figure` | The measured number on a number check, otherwise `null` |
| `figure_text` | The figure in words, with its unit |
| `step` | The index of the ladder rung, counted from 0 |
| `score` | The score that rung gives |
| `summary` | Today's answer to the check's question, in plain words |
| `read_at` | When it was read |
| `source_url` | Where it was read |

### `finds[check]`

`date`, `text`, `source_url` and `source_kind`, which is one of `data`, `peer_reviewed`, `preprint`, `official`, `press`, `other`.

### `history[check]`

A list of points, oldest first: `date`, `score` and `reconstructed`. A point is added when the score changes and on the first day of each month. Points from before the first run carry `reconstructed: true`. The score on any day is the score of the latest point on or before it.

### `runs`

`id` (the date), `started_at`, `finished_at`, `status` (`completed`, `incomplete`, `failed`), `checks_done`, `sources_opened` and an optional `note`.

### `log`

`id`, `at`, `run`, `check`, `did`, `found`, `source_url`, `score_before`, `score_after` and an optional `corrects`, which names the entry this one corrects.

**To change the shape:** raise `schema_version`, update `scripts/validate.py` and its tests, and update the website's reader in the same week. The website refuses a version it does not know and keeps showing its last good copy.

## The checks: `scripts/validate.py`

Plain Python 3 with no dependencies. It runs in three places: by the agent before it commits, by GitHub on every commit and pull request (`.github/workflows/validate.yml`), and in spirit by the website, which applies the same rules in its own code before it shows a file.

It checks the shape of both files, that every score is the one its rung gives, that every number lands on the rung it claims, that every reading and find has a source, that the agent's words are plain text, and, given the previous file, that nothing in the past was changed.

**To change it:** edit the script and add a test in `tests/test_validate.py` for the new rule.

## The website

The page lives at https://www.notacompany.com/tools/bitcoin-threat-monitor. The site is a Rails application. It:

1. fetches `rules.json` and `data.json` from this repository's `main` branch over HTTPS
2. validates them, and on any failure serves the last copy that passed
3. keeps a good copy for an hour, so GitHub being down does not take the page down
4. computes the total and the 12-month charts from `history`
5. draws the page, a plain-text version at `.md` and the RSS feed at `/rss`

The feed has one item for each log entry that changed a score and for each new find. A day with neither adds nothing.

The page's own words (the questions, the explanations, the limits) live in the site's repository. The figures, scores, finds and log all come from here.

## Running your own

Fork this repository, point an agent at AGENT.md on a daily schedule, and read `data.json` from wherever you like. The licenses allow it. Credit the original.
