# makefun-news-20261204

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/vikysimboh/makefun-news-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/vikysimboh/makefun-news-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

One newspaper front page summing up Friday 4 December 2026 in forty verified stories across seven regions.

## Run

```sh
python3 build_image.py
python3 main.py
```

`build_image.py` draws `entry.png` (1024x1024 PNG); `main.py` copies it to `/output` (or `$MAKEFUN_OUTPUT_DIR`). Deterministic: repeated runs produce identical bytes.
