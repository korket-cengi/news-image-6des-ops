[![u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/korket-cengi/news-image-6des-ops/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/korket-cengi/news-image-6des-ops/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# One Day in the World — Sunday, 6 December 2026

A one-page newspaper that sums up the world's news of Sunday 6 December 2026
in a single image, built for the [make.fun](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
bounty "Today's News in One Image: sum up Sunday 6 December 2026".

## What it shows

- **Lead story:** the firing squad execution at Fort Hood — Nidal Hasan,
  who killed 13 soldiers in 2009, is executed on Saturday 5 December, the
  first U.S. military execution since 1961.
- **Six sourced stories, each naming its source and the date 6 December 2026:**
  8 hostages dead at the Reko Diq mine in Pakistan (CNN, Reuters), the CIA
  chief on Putin and Ukraine (Reuters), the Gambia vote count (Reuters, AP),
  the Fujian tunnel fire (CCTV via Reuters), Labour's recount win in
  New Zealand (Reuters), and Bolsonaro leaving hospital (Reuters).
- **The day in numbers:** 15,000 at Bondi Beach, 26 dead in Fujian,
  a $1.5 trillion Pentagon ask, and 1.1 million voters in Gambia.

## How it works

`main.py` (Python 3.13, standard library only) draws the whole newspaper
procedurally — masthead, headlines, illustrations and every letter from a
hand-written 5×7 bitmap font — and writes `entry.png`. No network, no downloaded
assets, no randomness: two runs produce byte-identical output.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Output: a 1024×1024 PNG (`out/entry.png`, under 1 MiB).

## License

MIT — see [LICENSE](LICENSE).
