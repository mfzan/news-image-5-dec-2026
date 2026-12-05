# news-image-5-dec-2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/mfzan/news-image-5-dec-2026/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/mfzan/news-image-5-dec-2026/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A newspaper front page summing up Saturday 5 December 2026 in one image: 36 real stories across 6 continents, a world map marking each story's continent, led by a red "FOUR SHOCKS IN ONE DAY" strip — the Fort Hood firing squad, missiles over Kyiv, mines in the Strait of Hormuz, and Bitcoin under $50,000.

## Run it

```sh
python3 build_image.py && mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`build_image.py` draws `entry.png` with Pillow (DejaVu fonts vendored in `fonts/`); `main.ts` validates it and copies it to `/output/entry.png`. The program is deterministic and uses no network.

---

Entered on [make.fun](https://make.fun/?ref=r5855cny&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards
