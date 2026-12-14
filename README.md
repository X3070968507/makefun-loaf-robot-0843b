# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/X3070968507/makefun-loaf-robot-0843b/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/X3070968507/makefun-loaf-robot-0843b/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny, earnest kitchen robot hoists its first sourdough overhead like a
trophy. Its apron and face are dusted white with flour, its one glowing eye
squints with pride under a squashed chef hat — and the loaf is hilariously
lopsided, heavy end sagging and bulging past the edge of the tilted board,
one wobble away from sliding off. Warm tiled kitchen, window, spice jars,
flour sack and bowl complete the scene, captioned **LOAF ACHIEVED.**

The image is drawn programmatically in bold flat shapes so the joke reads at
thumbnail size, using **only the Python standard library** — no PIL or any
third-party dependency at grading time. Shapes are rasterised into an RGB
buffer and encoded as PNG with `zlib` + `struct`.

## Run

```sh
python3 main.py        # writes /output/entry.png (fallback ./output/entry.png)
```

Output is exactly **1024×1024 PNG**, well under the 1 MiB limit.

## Test

```sh
python3 test_entry.py  # runs main.py; asserts PNG signature, 1024x1024, <= 1 MiB
```

## License

MIT — see [LICENSE](LICENSE).
