# Axo Neon for the NES

1985, the second console. For one player or two at once, on an MMC3 cartridge.
A hundred caves, a giant in four of them, a short game of five, and a word of
four letters at every fifth cave: the same words as on the ColecoVision.

Left and right, A to jump, B to blow a bubble, START to pause. On the title
SELECT or the arrows choose one or two players; the first begins at the left,
the second at the right. Lives are each one's own, the score is common.

The giant is 80 by 72 dots, made of tiles and not of figures: less than a tile
further it is another bank of pictures, and at a tile further its 132 tiles are
written in one blank. Everything else that moves is figures, eight to a line at
most: when there are more they take turns, as in the games of the time.

    sh build.sh                 # build/axo-neon.nes
    FROM=4 FILM=moves SEED=2 sh build.sh    # one that plays a recorded game

Needs SDCC 4.6 and Python with numpy, Pillow. The compiler's own 6502 library is
not used: `src/lib.s` takes its place, and `gen/zero.py` shares out the zero page
between the modules.

- `gen/backdrops.py` - draws the kelp, the temple and the vents of `assets/`; the
  reef is the one of the demo in `../../nes`.
- `look.py` - presses buttons in Mesen and keeps the pictures asked for.
- `check.py` - a recorded game on the cartridge and on this computer, tick by
  tick, and how long each picture took.
- `film.py` - a film of a cartridge, with the sound made from what was written
  to the sound chip.

Seen in an emulator only, not yet on a console.
