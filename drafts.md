# Drafts / composition notes

Brief: tiny earnest kitchen robot, apron + face dusted white with flour, one
glowing eye squinting with pride, both arms hoisting a hilariously lopsided
sourdough loaf leaning like it may slide off the board, warm kitchen, joke
reads at thumbnail. Exactly 1024x1024 PNG, <= 1 MiB, stdlib only.

## Concepts considered

1. **Trophy hoist (chosen)** — robot center-frame, board overhead, loaf
   oversized and sagging off the low end, caption banner "LOAF ACHIEVED."
   Biggest silhouette, clearest at thumbnail: giant loaf / tiny robot / caption.
2. Side view carrying the loaf on one shoulder like a waiter — loaf reads
   smaller, slide-off gag weaker.
3. Robot face-down in flour, loaf perfect beside it — funny, but the brief's
   pride/hoist beat is lost.
4. Close-up face with loaf reflected in the eye — pretty, joke too subtle.

## Decisions

- One big glowing teal eye with the lid pressed down = squinting with pride;
  reads instantly, no second eye to muddy the expression.
- Loaf deliberately asymmetric: skinny tail left, heavy drooping end right,
  bulge spilling past the board edge, red wobble marks — "about to slide".
- Board tilted toward the heavy end; hands gripping both ends sell the effort.
- Squashed chef hat between head and board; flour blobs on face, apron and
  in the air; flour sack + bowl on the counter ground the kitchen.
- Warm cream/orange kitchen vs teal robot vs golden crust: three-value
  contrast that survives downscaling.
- Pure-stdlib rasteriser (rect/ellipse/polygon/thick-line primitives) +
  zlib/struct PNG encoder, so grading needs no PIL. Flat shapes keep the
  file tiny (~23 KB, far under 1 MiB).
- Caption in a hand-rolled 5x7 bitmap font on a dark banner — legible small,
  no font file dependency.
