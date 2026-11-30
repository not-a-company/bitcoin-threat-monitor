# The scoring rules

This file is written from `rules.json` by `scripts/render_docs.py`. Change the rules there.

Every check gets a score from 0 to 10. 0 means no sign of trouble. 10 means it has happened.

## The total

The average of the nine scores, to one decimal place.

When any single check scores 8 or more, the total is at least that score.

| Total | Band | What it means |
| --- | --- | --- |
| 0 to 3 | Low | No check shows a serious risk to what protects Bitcoin. |
| 3 to 5 | Moderate | Several checks have moved, and none shows a serious risk. |
| 5 to 8 | High | At least one check shows a risk that is rising. |
| 8 to 10 | Severe | At least one part of what protects Bitcoin is at serious risk. |

## Can anyone crack the keys that guard coins?

### Has anyone cracked a Bitcoin-style key?

`keys-cracked`. The length in bits of the longest elliptic-curve key recovered in public. A key recovered from a known, narrower range counts by the size of that range. One event outside this count also sets the score: a confirmed break of RSA-2048. Bitcoin does not use RSA, but a method that breaks it is likely to threaten Bitcoin's kind of key as well. A rumor or a report with no published proof never counts.

| Score | When |
| --- | --- |
| 1 | The longest key cracked is under 130 bits |
| 3 | 130 to 159 bits |
| 5 | 160 to 199 bits |
| 8 | 200 to 255 bits |
| 9 | A break of RSA-2048 is confirmed by published proof: a factored challenge number, a published method, or a recognized cryptography body |
| 10 | A key of Bitcoin's length, 256 bits, is cracked |

### Has anyone broken the seal on Bitcoin's records?

`seal-broken`. The most rounds of SHA-256 reached by any published collision or preimage attack on the hash itself that is faster than brute force. Attacks on weakened variants, such as pseudo-preimages and semi-free-start collisions, are noted in the find and do not count.

| Score | When |
| --- | --- |
| 1 | 40 rounds or fewer |
| 2 | 41 to 47 rounds |
| 4 | 48 to 55 rounds |
| 7 | 56 to 63 rounds |
| 10 | All 64 rounds |

### Have the earliest coins started to move?

`early-coins`. Coins mined in 2009 or 2010 that were reported as moved in the last 30 days, and whether an owner is known.

| Score | When |
| --- | --- |
| 0 | None moved |
| 2 | Some moved, and the owner is known or the movement is ordinary |
| 6 | Over 1,000 bitcoin moved with no known owner |
| 10 | The earliest coins are moving in large numbers with no known owner |

### Are governments bringing their deadlines forward?

`deadlines`. The dates standards agencies have set for retiring today's public-key signatures, and whether any agency moved its date earlier in the last 12 months.

| Score | When |
| --- | --- |
| 1 | No agency moved its date in 12 months |
| 4 | One agency moved its date earlier |
| 7 | Several agencies moved their dates earlier |
| 10 | An agency ordered an immediate change |

## Is Bitcoin's own software under strain?

### Are serious bugs being found faster?

`software-bugs`. Security advisories published for Bitcoin Core in the last 12 months, compared with the 12 months before, and the severity of the most recent.

| Score | When |
| --- | --- |
| 1 | No critical bug in 12 months, and no more fixes than the year before |
| 2 | More fixes announced than the year before, none critical in 30 days |
| 5 | A critical bug fixed in the last 30 days |
| 10 | A critical bug is open or being used |

### Has Bitcoin's record of payments been rewritten?

`rewritten-records`. The deepest replacement of blocks on the main chain, the one most mining follows, in the last 30 days. A minority chain that splits away and is abandoned is recorded as a find and does not count.

| Score | When |
| --- | --- |
| 0 | Single blocks only, or none |
| 4 | Two blocks replaced at once |
| 7 | Three to five replaced at once |
| 10 | Six or more replaced at once |

### How many computers run out-of-date software?

`old-software`. The share of reachable nodes running a version older than the three newest major versions of Bitcoin Core.

| Score | When |
| --- | --- |
| 1 | Under 20% |
| 3 | 20% to 40% |
| 5 | 40% to 60% |
| 7 | Over 60% |

## Could a few miners take control?

### Do a few groups do most of the mining?

`mining`. The fewest mining pools whose shares of the last week's blocks add up to more than half.

| Score | When |
| --- | --- |
| 1 | Four or more groups needed to pass half |
| 4 | Three groups |
| 7 | Two groups |
| 10 | One group |

## Is Bitcoin preparing a stronger defense?

### Has Bitcoin chosen a stronger kind of key?

`stronger-key`. How far a replacement signature has come: proposed, chosen, given a date, switched on.

| Score | When |
| --- | --- |
| 0 | Switched on |
| 2 | Given a date |
| 3 | Chosen |
| 5 | Proposed |
| 6 | No proposal exists |
