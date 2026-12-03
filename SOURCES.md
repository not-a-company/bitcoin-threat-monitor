# The sources

This file is written from `rules.json` by `scripts/render_docs.py`. Change the sources there.

Every figure on the page comes from one of these. The agent opens them on each run and records which one a reading rests on.

## Has anyone cracked a Bitcoin-style key?

| Source | What the agent reads there |
| --- | --- |
| [IACR Cryptology ePrint Archive](https://eprint.iacr.org/) | New papers on the elliptic-curve discrete logarithm problem |
| [arXiv, cryptography and security](https://export.arxiv.org/rss/cs.CR) | New preprints on elliptic-curve and quantum attacks |
| [Wikipedia, discrete logarithm records](https://en.wikipedia.org/wiki/Discrete_logarithm_records) | The standing public records, each with its citation |
| [Bitcoin puzzle transaction tracker](https://privatekeys.pw/puzzles/bitcoin-puzzle-tx) | Which range-limited keys on Bitcoin's own curve have been recovered |
| [Wikipedia, RSA numbers](https://en.wikipedia.org/wiki/RSA_numbers) | Which RSA challenge numbers have been factored in public, each with its citation. RSA-2048 is on the list |
| News search | Reports and rumors of a break with no paper behind them yet, each logged as an unconfirmed claim |
| [Agency statements on cryptographic advances](https://www.nsa.gov/Press-Room/Press-Releases-Statements/) | Statements by NSA, CISA, NIST, NCSC, BSI or ANSSI on discoveries that affect cryptography in use, read for which algorithms they name |
| [Cryptography Incident Review Group, statements](https://cirg.org/) | Cryptographers' joint assessments of claimed breaks |

## Has anyone broken the seal on Bitcoin's records?

| Source | What the agent reads there |
| --- | --- |
| [IACR Cryptology ePrint Archive](https://eprint.iacr.org/) | New papers on SHA-2 cryptanalysis |
| [arXiv, cryptography and security](https://export.arxiv.org/rss/cs.CR) | New preprints on hash function attacks |
| [Wikipedia, SHA-2](https://en.wikipedia.org/wiki/SHA-2) | The table of published attacks, each with its citation |
| News search | Reports and rumors of an attack on the seal with no paper behind them yet, each logged as an unconfirmed claim |

## Have the earliest coins started to move?

| Source | What the agent reads there |
| --- | --- |
| [mempool.space](https://mempool.space/) | The transactions themselves, to confirm a reported movement |
| [Whale Alert](https://whale-alert.io/) | Reports of dormant addresses becoming active |
| News search | Reports of early coins moving, each traced back to its transaction |

## Are governments bringing their deadlines forward?

| Source | What the agent reads there |
| --- | --- |
| [NIST, transition to post-quantum cryptography standards (IR 8547)](https://csrc.nist.gov/pubs/ir/8547/ipd) | The United States' dates for deprecating and disallowing today's signatures |
| [NIST, post-quantum cryptography project](https://csrc.nist.gov/projects/post-quantum-cryptography) | Announcements that change those dates |
| [NCSC, timelines for migration to post-quantum cryptography](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines) | The published migration milestones |
| [European Commission, coordinated roadmap for the transition to post-quantum cryptography](https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography) | The European Union's milestones |
| [NSA, press releases and the post-quantum cryptography resource hub](https://www.nsa.gov/Cybersecurity/Post-Quantum-Cryptography-Resource-Hub/) | Advisories and dates for national security systems (CNSA 2.0), including calls to move faster |
| [CISA, post-quantum cryptography initiative](https://www.cisa.gov/quantum) | Joint statements and guidance with NSA and NIST |
| [BSI, quantum-safe cryptography](https://www.bsi.bund.de/EN/Themen/Unternehmen-und-Organisationen/Informationen-und-Empfehlungen/Quantentechnologien-und-Post-Quanten-Kryptografie/quantentechnologien-und-post-quanten-kryptografie_node.html) | Germany's recommendations and dates |
| [ANSSI, post-quantum cryptography](https://cyber.gouv.fr/en/publications/anssi-views-post-quantum-cryptography-transition) | France's position and its migration phases |
| Search of official advisories | Every run, a news search for advisories, statements and orders on post-quantum migration from any national cryptography or security agency, each traced to the agency's own page |

## Are serious bugs being found faster?

| Source | What the agent reads there |
| --- | --- |
| [Bitcoin Core security advisories](https://bitcoincore.org/en/security-advisories/) | Every advisory with its date and severity |
| [Bitcoin Core announcements feed](https://bitcoincore.org/en/rss.xml) | New advisories and releases |
| [National Vulnerability Database](https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=bitcoin%20core) | Severity scores for each published vulnerability |

## Has Bitcoin's record of payments been rewritten?

| Source | What the agent reads there |
| --- | --- |
| [fork.observer](https://fork.observer/) | The chain tips seen by nodes running different software |
| [mempool.space](https://mempool.space/) | Recent blocks, to confirm a replacement |

## How many computers run out-of-date software?

| Source | What the agent reads there |
| --- | --- |
| [Bitnodes](https://bitnodes.io/api/v1/snapshots/latest/) | The software version of every reachable node |
| [Bitcoin Core releases](https://github.com/bitcoin/bitcoin/releases) | Which major versions are the three newest |

## Do a few groups do most of the mining?

| Source | What the agent reads there |
| --- | --- |
| [mempool.space mining pools](https://mempool.space/api/v1/mining/pools/1w) | How many of the last week's blocks each pool found |

## Has Bitcoin chosen a stronger kind of key?

| Source | What the agent reads there |
| --- | --- |
| [Bitcoin Improvement Proposals](https://github.com/bitcoin/bips) | The status line of each proposal on post-quantum signatures |
| [Bitcoin Optech newsletter](https://bitcoinops.org/feed.xml) | Weekly summaries of protocol discussion |
| [Bitcoin Core releases](https://github.com/bitcoin/bitcoin/releases) | Whether a release carries an activation |
