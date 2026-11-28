# Contributing

This monitor is open so that it can be corrected. If you see a mistake, or something the agent missed, send a pull request. Every change is checked by the same script that checks the agent's own commits, and a person reviews and merges it.

## What you can change

### Correct the activity log

An entry in `data.json` under `log` misread its source, gave the wrong figure or drew the wrong conclusion.

Past entries are never edited. Add a new entry that corrects the old one:

```json
{
  "id": "2026-12-03-mining-correction-1",
  "at": "2026-12-03T10:15:00Z",
  "run": "2026-12-03",
  "check": "mining",
  "did": "Recounted last week's blocks on mempool.space.",
  "found": "The three largest groups did 61.4%. The earlier entry counted one group twice.",
  "source_url": "https://mempool.space/api/v1/mining/pools/1w",
  "score_before": 4,
  "score_after": 4,
  "corrects": "2026-12-02-mining"
}
```

`run` names the run the correction belongs with, which is the most recent one. If the correction changes the score, update `readings` and add a point to `history` for the day of the correction.

### Report a find the agent missed

A paper, an official notice, a movement of early coins or a change to a proposal that belongs under one of the nine checks.

Add a log entry as above, without `corrects`, and update `finds` for that check if yours is newer. Give the address of the primary source: the paper, the transaction, the notice. A news article is a lead, so follow it to its source first.

### Propose a better source

Edit the check's `sources` in `rules.json`, then run `python3 scripts/render_docs.py` so SOURCES.md follows. Say in the pull request why the source is better: more direct, more complete or more reliable.

### Propose a change to a scoring rule

This has the highest bar, because it changes what the number means.

Edit the ladder in `rules.json` and run `python3 scripts/render_docs.py`. In the pull request, give:

1. the argument for the change
2. what each past score for that check would have been under the new rule
3. whether the total would have crossed a band at any point

A rule change is decided by the maintainer. When one is accepted, the page says so in its log, and past scores are kept as they were recorded.

### Improve the code or the documents

The validator, its tests, the documents and the workflow are all open to improvement. Keep the validator free of dependencies: it runs on a plain Python 3.

## What a pull request cannot do

- Change or remove a past log entry, run or history point. The check refuses it.
- Add a reading or a find with no source.
- Set a score its ladder does not give.
- Add opinion, advice or a forecast. The monitor reports.

## Before you open it

```
python3 -m unittest discover tests
python3 scripts/render_docs.py --check
git show origin/main:data.json > /tmp/previous.json
python3 scripts/validate.py --previous /tmp/previous.json
```

All four must pass. The same commands run on your pull request.

## How to write

The page is read by people who hold bitcoin and have no technical training. Write the way it does:

- plain words, with a term's meaning beside it the first time
- sentences under 25 words
- what happened, when, and where it can be read
- no markup inside `data.json` text

## Disagreeing with the score

People will think the total should be higher or lower. That is a fair thing to argue. Argue it as a proposed change to a rule, with the three items above, so the argument can be weighed on its merits.

## Conduct

Be civil and stick to sources. Pull requests that promote a product, a coin or a price view are closed.
