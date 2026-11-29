# THE WORLD TODAY — Sunday, 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Indrawan89/makefun_news_29/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Indrawan89/makefun_news_29/reward.svg)](https://make.fun/c/news-image-20261129)

One image summing up the world's news of Sunday, 29 November 2026:
**41 dated stories across 10 regions**, a world map with 10 numbered
story pins, a UTC timeline, and a date-check audit in the footer.

Lead story: **Spain votes** — general election day, PP ahead in the
polls, Vox eyeing a first place in government.

## How it works

`main.py` is pure Python standard library. It draws the poster from
scratch (its own PNG encoder, its own 5x7 bitmap font, no external
files) and writes it to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output/entry.png`).

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Contents

- `main.py` — the program (draws the poster)
- `entry.png` — the rendered poster (1024x1024, under 1 MiB)
- `PROGRESS.md` — build log
- `LICENSE` — MIT
