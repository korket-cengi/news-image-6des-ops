# One Day in the World — Sunday 6 December 2026

A one-page newspaper front page summing up the day's world news in a
single 1024x1024 image: a navy masthead, the Fort Hood lead story in
full width, six story cards — Reko Diq, Putin/Ukraine, The Gambia,
Fujian, Labour New Zealand and Bolsonaro — each named with its source
and date, and a "The Day in Numbers" strip.

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/korket-cengi/news-image-6des-ops/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/korket-cengi/news-image-6des-ops/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

## How it is made

`main.py` is a single self-contained Python script (standard library
only). It draws the whole page — masthead band, lead story, story
cards and numbers strip — with a small 5x7 bitmap font and a
hand-written PNG encoder, then writes `one-day-in-the-world.png`.

```sh
python3 main.py
```

The output is deterministic: running it twice produces byte-identical
files.
