# Who, Me? — The Cat Denies Everything

![make.fun](https://img.shields.io/badge/make.fun-bounty-orange)
![owner](https://img.shields.io/badge/owner-RizQ2023-blue)
![license](https://img.shields.io/badge/license-MIT-green)

One frame, one lie. An orange cat sits squarely on the keyboard, one paw
raised palm-out in a stop gesture — "WHO, ME?" — while its other paw is
still pressing the big red ENTER key. Behind it the monitor glows with
rows of gibberish and a red banner: SENT BOSS. The denial and the evidence
land in the same glance, which is the whole joke.

## How it works

`main.py` is a pure-standard-library rasterizer: no Pillow, no network, no
randomness. It draws the scene with scanline-filled polygons, ellipses,
arcs and a hand-built 5x7 bitmap font on a 2048x2048 supersampled canvas,
box-downsamples to 1024x1024, and encodes the PNG itself with `zlib`.
The picture is written to `$MAKEFUN_OUTPUT_DIR/entry.png` (falling back to
`$ENTRY_OUT`, then the current directory), then read back and checked for
the PNG signature, exact 1024x1024 dimensions, and the 1 MiB gate.

Entry for the make.fun bounty "Deny Everything: The Cat on the Keyboard":
https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Rizq2023/cat-deny-keyboard-baru-20261217/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Rizq2023/cat-deny-keyboard-baru-20261217/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
