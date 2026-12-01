# Tiny Robot Coffee Buddy

[![Tiny Robot Coffee Buddy Art Jam](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![Rank](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/arshamax16/tiny-robot-coffee-buddy-20261201/rank.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![Reward](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/arshamax16/tiny-robot-coffee-buddy-20261201/reward.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)

Entry for the [Tiny Robot Coffee Buddy Art Jam](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f) on make.fun: one square PNG of the cutest tiny robot buddy holding a cup of coffee.

## The picture

A tiny cream-white robot with a big expressive face — huge sparkling eyes with lashes, rosy cheeks, a warm smile — holds a terracotta mug of steaming coffee with both hands. A gold star tops its antenna, coffee beans and sparkles float around it, and a soft warm glow fills the cream background. Drawn as clean flat vector-style art with tidy brown outlines, so it stays readable as a game icon at small size.

## How it is made

`main.py` (Python 3 standard library only — `struct` + `zlib` for the PNG encoder, no network, no randomness) draws the picture from scratch with its own tiny rasterizer (circles, ellipses, rounded rectangles, polygons, thick lines, arcs, stars, hearts) and writes a deterministic 1024x1024 PNG to `/output/entry.png`.

Run it:

```sh
python3 -P -s main.py
```

## License

MIT — see [LICENSE](LICENSE).
