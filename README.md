# The World Today — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/aurorabelle788/news-image-20261129-v1/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/aurorabelle788/news-image-20261129-v1/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Sum up 29 November's world news in one image — entry for the
[news-image-20261129 bounty](https://make.fun/bounty/news-image-20261129).

## What it is

`main.py` (Python 3.13, standard library only) draws a newspaper-style
front page — masthead, UTC timeline strip, one lead story, 10 featured
stories and an "ALSO TODAY" index of 40 more stories, 51 stories in
all — and writes it to `/output/entry.png` (1024x1024, under 1 MiB).
It draws the image pixel by pixel with an embedded 5x7 bitmap font
and encodes the PNG with `zlib` + `struct`: no network, no randomness,
no timestamps, so two runs write byte-identical files.

## The day's news

Every story happened or was first reported on Sunday 29 November 2026,
with its source printed directly under it (featured stories) or beside
it (index) and a CONFIRMED or CLAIM tag on its fact status. Lead story:
Spain votes in a snap general election. Featured: KMT wins Taiwan's
local vote and the nuclear referendum passes; Myanmar strikes kill 21
at a wedding; Netanyahu offers a unity deal to Eisenkot; a blast at a
school depot kills 10 children in Kunar; the IRGC says two more tankers
hit mines off Hormuz; Spain reach the Davis Cup final; Gukesh and
Sindarov draw game 4 of the World Championship; a magnitude 5 quake
shakes Los Angeles; a cyber attack hits the UK's benefits systems;
funerals for two MSF staff killed in Gaza. The index adds 40 more,
from Black Friday's $13.1bn online spend to the World Chess
Championship, the Macy's parade and the WWE WarGames results.

Date check: every story was verified against a report dated 29 November
2026 (or, for Saturday's events, first reported on 29 November in some
time zone). Excluded as too old: the COP31 collapse (22 Nov), the
Cloud One breach (27 Nov) and the Kuwait drone deaths (26 Nov).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see `LICENSE`.
