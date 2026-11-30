# Bitcoin threat monitor

A daily, public record of the risk to Bitcoin's security, scored from 0 to 10.

The page: https://www.notacompany.com/tools/bitcoin-threat-monitor

This repository is everything behind that page: the data, the scoring rules, the sources, the instructions the agent follows and the checks that keep it honest. Every daily update is a commit, so anyone can see what changed and when.

## Why this exists

If you hold bitcoin, you have seen the stories. A new AI model solves a problem that stood for decades. A quantum computer reaches a new record. Each time, someone writes that Bitcoin is next.

Some of those stories describe real research. Many describe nothing that changes Bitcoin today. From a headline, the two look the same.

The useful question is a narrow one: has anything happened that would let someone take coins or rewrite Bitcoin's record of payments? An event of that kind would leave traces in public, in a small number of known places. This monitor checks those places every day and writes down what is there.

It reports what happened and when, with a link to the source. It scores each check by a rule anyone can read. It makes no forecast and gives no advice.

The list of what to watch was inspired by a report from Social Capital Research, written for the members of its community.

## The nine checks

| Area | Check | What it measures |
| --- | --- | --- |
| Keys | Has anyone cracked a Bitcoin-style key? | The longest elliptic-curve key recovered in public, against Bitcoin's 256 bits |
| Keys | Has anyone broken the seal on Bitcoin's records? | The rounds of SHA-256 reached by the best published attack, out of 64 |
| Keys | Have the earliest coins started to move? | Coins mined in 2009 or 2010 that moved in the last 30 days |
| Keys | Are governments bringing their deadlines forward? | The dates standards agencies have set for retiring today's signatures |
| Software | Are serious bugs being found faster? | Security fixes announced for Bitcoin Core, by count and severity |
| Software | Has Bitcoin's record of payments been rewritten? | The deepest replacement of recent blocks in the last 30 days |
| Software | How many computers run out-of-date software? | The share of reachable nodes on an old version |
| Mining | Do a few groups do most of the mining? | The fewest pools it takes to pass half of all mining |
| Readiness | Has Bitcoin chosen a stronger kind of key? | How far a replacement signature has come |

## The score

Every check gets a score from 0 to 10 from its own ladder. 0 means no sign of trouble. 10 means it has happened. The ladders are in [RULES.md](RULES.md).

The total is the average of the nine scores. There is one exception: when any single check scores 8 or more, the total is at least that score. One serious risk is enough, so eight quiet checks must never hide it.

The score covers security only. It leaves out price swings, lost passwords, failed exchanges and new laws.

A score is a judgment written down as rules. Another careful person could draw the ladders differently. That is why every rule is published here and printed on the page beside its score.

## How it runs

1. An agent runs once a day at 06:30 UTC. It is set up as a Bitcoin researcher who specializes in cryptography. Its instructions are in [AGENT.md](AGENT.md).
2. It opens the sources in [SOURCES.md](SOURCES.md), applies the rules, and writes what it did and what it found into [`data.json`](data.json).
3. It commits that file. A check runs on the commit (see below).
4. The website reads `data.json` and `rules.json` from this repository and draws the page and its RSS feed from them.

[ARCHITECTURE.md](ARCHITECTURE.md) explains each piece and how to change it.

## What keeps it honest

`scripts/validate.py` runs on every commit and every pull request. It refuses:

- a score that its ladder does not give for its figure
- a score outside 0 to 10
- a score raised by a confirmed event, such as a break of RSA-2048, when the find behind it is a press report or a post
- a reading or a find with no source
- any change to a past log entry, run or score
- markup in the agent's words

The website runs the same checks on the file before it shows it, and keeps the last good copy when a file fails.

Run them yourself:

```
python3 -m unittest discover tests
python3 scripts/validate.py
```

## Files

| File | What it is |
| --- | --- |
| [`data.json`](data.json) | Today's readings, the latest find for each check, the score history, the agent's runs and the activity log |
| [`rules.json`](rules.json) | The nine checks, their ladders, their sources and how the total is worked out |
| [RULES.md](RULES.md) | The rules in words, written from `rules.json` |
| [SOURCES.md](SOURCES.md) | Every source by check, written from `rules.json` |
| [AGENT.md](AGENT.md) | The instructions the agent follows |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the pieces fit and how to change them |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to send a correction, a missed find, a better source or a change to a rule |

## Following it

- The page: https://www.notacompany.com/tools/bitcoin-threat-monitor
- The RSS feed, for people and AI agents alike: https://www.notacompany.com/tools/bitcoin-threat-monitor/rss
- The page as plain text: https://www.notacompany.com/tools/bitcoin-threat-monitor.md
- The raw data: https://raw.githubusercontent.com/not-a-company/bitcoin-threat-monitor/main/data.json

## Corrections

Found a mistake in the log, or a find the agent missed? [CONTRIBUTING.md](CONTRIBUTING.md) explains how to send it.

## License

The code is under the MIT license. The data and the words are under Creative Commons Attribution 4.0. See [LICENSE](LICENSE) and [LICENSE-DATA.md](LICENSE-DATA.md).

Made by [notacompany](https://www.notacompany.com). Independent research and capital for the economy of the future.
