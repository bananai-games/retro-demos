# Axo Neon for the NES

## ⬇️ [Download everything in one zip](https://github.com/bananai-games/retro-demos/raw/main/axo-neon/nes/axo-neon-nes.zip)

**The game, its instructions, and the label, booklet and box to print.** Free.

<img src="printed/mock.png" width="720" alt="Drawn: the box, the booklet and the cartridge">

1985, the second console. For one player or **two at once**, on an MMC3
cartridge: [`axo-neon.nes`](axo-neon.nes), with [`axo-neon.txt`](axo-neon.txt): controls and
licence. A hundred caves, a giant in four of them, a short game of five, and a
password at every fifth cave: the same words as on the ColecoVision.

**Controls:** left and right, A to jump, B to blow a bubble, START to pause. On
the title SELECT or the arrows choose one or two players; the first begins at
the left, the second at the right. Lives are each one's own, the score is common.

## How it works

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

## On a real cartridge

[`printed/`](printed) has what goes on and around one, in the manner of the black
boxes of 1985. Names, pictures and seal are our own: this is an unofficial game,
not made, licensed or approved by Nintendo. Print at 100%.

| | |
|---|---|
| Label | [`sheet.pdf`](printed/sheet.pdf), A4: 55.4 by 97.3 mm, of which 7.2 fold over the top, and a card for the back |
| Booklet | [`booklet.pdf`](printed/booklet.pdf), two A4 sheets on both sides, flipped on the short edge: cut across the middle, put the four strips one in the other, fold, staple. To read it: [`booklet-pages.pdf`](printed/booklet-pages.pdf) |
| Box | [`box.pdf`](printed/box.pdf), A3, on card of about 300 g: 126 by 177 by 23 mm |

The measures are collectors' ones, not official. `python label.py`, `box.py` and
`booklet.py` make them again; `python ../bundle.py nes` makes the zip.

Seen in the emulator Mesen only, not yet on a console.
