# news-image-20261205-bot

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/0xZep0/news-image-20261205-bot/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/0xZep0/news-image-20261205-bot/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

"Saturday, settled" — the Sunday-morning edition of Saturday 5 December 2026: one 1024×1024 image summing up the day's world news with final outcomes, not fixtures. Chelsea 3-0 Liverpool at full time, Gambia counting marbles through the night, and the Fort Hood execution carried out lead 29 dated stories (13 illustrated cards + 16 numbered briefs), each with named sources and a status tag (FINAL / COUNTING / CONFIRMED / OFFICIAL / REPORTED / CLAIM / TODAY / SAT UPDATE), a 7-figure KPI strip cross-referenced to story numbers, a UTC timeline, a numbered world map, and a two-row DATE CHECK footer listing tempting stories left out because they belong to other days. Every story was re-verified on 6 Dec 2026 as having happened, been set for, or first been confirmed on Saturday 5 December 2026; where Sunday-morning leaders disagreed (Reko Diq, Fujian, Gaza, Sydney, Bitcoin, Houthi), the conflicts were reconciled against 5-Dec-dated reporting — see `STORY_AUDIT.md`.

The image is rendered by `render.py` (Python + Pillow) at 2048×2048 and downscaled to 1024×1024; all 13 scenes are original flat illustrations drawn in code, no photographs. This v2 is a full rewrite built after Saturday's results were known, replacing the midday v1.

## Run it

Ship the committed image to the output directory (stdlib only):

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Re-render the image from the story data (requires Pillow):

```sh
python3 render.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=97vd661v&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
