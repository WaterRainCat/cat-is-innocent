# cat-is-innocent

[![make.fun](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/WaterRainCat/cat-is-innocent/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/WaterRainCat/cat-is-innocent/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)


One image for the make.fun competition "One Image: The Cat Is Innocent".

`main.py` draws a single 1024×1024 PNG using only the Python standard
library — a small hand-rolled raster canvas (filled ellipses, polygons,
thick lines, alpha blending) plus a minimal PNG encoder built on `zlib`
and `struct`. No Pillow, no other dependencies.

## What it draws

A big orange cat sits primly front and centre, front paws together, eyes
closed in serene smugness, a gold halo floating above its ears. Beside it
lies a tipped-over, visibly empty goldfish bowl in a puddle of spilled
water, and a trail of wet pawprints leads from the bowl straight to the
cat's feet. The punchline: a tiny coral-red fish tail sticks out of the
corner of the cat's mouth.

Flat bold shapes, thick outlines, and a dark teal wall with a cream
spotlight arch keep the gag readable at thumbnail size. No caption needed —
the cat is innocent, obviously.

## How to run

```sh
python3 main.py
```

This writes `/output/entry.png` (creating `/output` if needed). For local
testing, point the output elsewhere with an environment variable:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/cat-test python3 main.py
# writes /tmp/cat-test/entry.png
```

The output is a 1024×1024 PNG, well under the 1 MiB limit.
