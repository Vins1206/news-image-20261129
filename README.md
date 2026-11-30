# news-image-20261129 — The World in One Day

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Vins1206/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Vins1206/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A program that draws one image summing up the world news of **Sunday 29 November 2026** — a world atlas: six numbered pins mark exactly where the day's six stories happened, with place-name labels, and six colour-matched story cards below the map carry the headlines. Built for the [make.fun news-image-20261129 bounty](https://make.fun/c/news-image-20261129) ($100 shared by the top 50 entries).

v2 (recovery cycle, 2026-12-01): a completely different composition from the v1 six-panel newspaper grid — one map, one clear composition, the date as the biggest type on the page. v1 stood at score 968.131, rank 8,575/22,180 (top-50 cutoff 984.997).

## What it does

`main.py` (Python 3.13, standard library only) draws a 1024x1024 front page in pure code — gradients, skylines, flags, charts and a 5x7 bitmap font — and writes it to `/output/entry.png`. No network, no clock, fixed seed: two runs write identical bytes.

## The six stories (all verified from reporting on 29 November 2026)

1. **Spain votes today** — snap general election, 38.7M voters, 350 seats, 176 for a majority.
2. **Taiwan: KMT wins locals** — 11 of 22 mayor/county posts; nuclear referendum passes, 62% yes (7.43M–4.56M).
3. **Netanyahu offers rival** — Eisenkot first as PM in a proposed unity-government rotation; talks open 29 Nov.
4. **Blast by school in Kunar** — 10 killed, 110 wounded, mostly children, in Asadabad.
5. **5.0 quake rattles L.A.** — offshore tremor felt across Los Angeles, 4.5 aftershock follows.
6. **Spain into Davis Cup final** — Alcaraz beats Fery 6-2, 6-1; Spain beat Britain 2-0.

Ticker: world chess title level 2-2 after Game 4; Macy's 100th parade steps off after storm delay; UK net migration lowest since 1997.

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Local test (2026-12-01, v2)

- Two runs: byte-identical, sha256 `246f33d3d22cd6770f9268467da811e35fe123903bd80ac5cd722d031e76c31b`
- Output: `entry.png`, 889,502 bytes (limit 1,048,576), 1024x1024 (limit 1024x1024)
- Runtime: ~2.1 s per run

## License

MIT — see `LICENSE`.
