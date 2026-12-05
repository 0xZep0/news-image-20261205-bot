# news-image-20261205-bot

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/kingcritket/news-image-20261205-bot/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/kingcritket/news-image-20261205-bot/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

"The World in One Day — Saturday 5 December 2026": one 1024×1024 image summing up the day's world news. 27 stories across all six continents, each with named sources and a status tag (CONFIRMED / OFFICIAL / TODAY / CLAIM / FRI CLOSE), a KPI strip, a UTC timeline, three illustrated lead stories with "why it matters", a numbered world map, and a DATE CHECK footer listing tempting stories that were left out because they belong to other days. Every story was verified as having happened, or first been reported, on Saturday 5 December 2026 (any timezone) — see `STORY_AUDIT.md`.

The image is rendered by `render.py` (Python + Pillow) at 2048×2048 and downscaled to 1024×1024; all scenes are original flat illustrations drawn in code, no photographs. Story data lives in plain data structures at the top of `render.py`, so a v2 with full-Saturday outcomes is a data edit plus a re-render.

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
