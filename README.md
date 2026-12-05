# The World in One Day — Saturday 5 December 2026

One image that sums up the world's news of **Saturday 5 December 2026**:
militants storm Barrick's Reko Diq mine camp in Balochistan and seize
hostages, Gambia votes in a seven-candidate presidential election, and
the US Army prepares its first execution in 65 years at Fort Hood —
plus the deepening Bitcoin rout, a Labour win confirmed by recount in
New Zealand, overnight floods in Gaza's tent camps and the day's
earthquakes, drawn as a single broadsheet front page with a dotted
world map, a UTC timeline and a dated audit of the stories left out.

Entered in the make.fun bounty
[news-image-20261205](https://make.fun/c/news-image-20261205).

![competition](https://make.fun/badge/news-image-20261205.svg)
![rank](https://make.fun/badge/news-image-20261205/sutenosakamoto-gif/news-image-20261205/rank.svg)
![reward](https://make.fun/badge/news-image-20261205/sutenosakamoto-gif/news-image-20261205/reward.svg)

## How it works

- `content.py` — the day's stories, numbers, timeline, map pins and
  exclusions as structured data.
- `render.py` — draws the page with PIL and real fonts, runs its own
  QA (text overflow, glyph coverage, pin spacing, source coverage),
  and writes `page.png`.
- `main.py` — the entry program: copies `page.png` to
  `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`).

Run it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
