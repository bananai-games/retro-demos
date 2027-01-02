# Axo Neon for the ColecoVision

## ⬇️ [Download everything in one zip](https://github.com/bananai-games/retro-demos/raw/main/axo-neon/colecovision/axo-neon-colecovision.zip)

**The game, its instructions, and the label, booklet and box to print.** Free.

<img src="printed/mock.png" width="720" alt="Drawn: the box, the booklet and two cartridges, the American shell and the European one">

A game for the ColecoVision (1982) with Opcode's **Super Game Module** (2012):
24 KB more of memory and three more voices. Without the module it says so and
stops. A MegaCart of 128 KB, ready to play:
[`axo-neon.col`](axo-neon.col), with [`axo-neon.txt`](axo-neon.txt): controls and licence.

**Controls:** the stick walks, the left button (or up) jumps, the right button
blows a bubble, `*` or `#` pauses. After GAME OVER the left button goes on from
the same cave with no points, the right one ends. Left alone, the title shows a
game being played. The menu has the hundred caves, a password to go on from every
fifth one, and the short game of five that is in the film.

## How it works

- Every tile of the screen has its own dots, and they are kept in the module's
  memory too. Bubbles are drawn into that copy by exclusive or, a second time to
  take them away, so they pass over rock, words and one another.
- The axolotl, the enemies, the fruit and the bubbles just blown are the chip's
  own figures, four to a line. Who is first changes at each picture.
- The giant is 64 by 56 dots, in tiles, at every second dot: 64 pictures of it.
- The hundred caves fill 12 KB, in the room the giant leaves in its banks; five
  kinds of rock in four colours.
- The game is worked out 60 times a second. Some pictures take longer than one
  turn of the beam and the next ones make up for it: in the films no tick is lost.

Code, pictures and music were made with Claude. No line of Coleco's is included.

## On a real cartridge

Everything to make one yourself, in the manner of 1982, is in [`printed/`](printed).
Print at 100%; every sheet can be made again in another size.

| | |
|---|---|
| Label | [`sheet.pdf`](printed/sheet.pdf), A4: a front of 70 by 89 mm, whose top strip folds over the end, in the American manner or the European one, and a card for the back |
| Booklet | [`booklet.pdf`](printed/booklet.pdf), one A4 sheet on both sides, flipped on the long edge: cut across the middle, fold, put the page with the controls inside, staple. To read it: [`booklet-pages.pdf`](printed/booklet-pages.pdf) |
| Box | [`box.pdf`](printed/box.pdf), A3, on card of about 300 g: 140 by 190 by 22 mm |

No official size was found, so measure the cartridge before cutting;
`python printed/label.py 70 89 18.5` and `python printed/box.py 140 190 22` make
others. None of it has been printed yet. It is free for yourself or a friend; to sell, ask first.

## Building

    sh build.sh                        # build/axo-neon.col
    ART=1 sh build.sh                  # the two big pictures and the giant too
    N=1000 sh build.sh                 # quicker to compile, slower to run
    FILM=../build/x.bin SEED=2 START=100 sh build.sh   # one that plays by itself a list
                                       # made by core/play.c, from that cave (100: the short game)

It needs SDCC 4.6.0 in `C:\Program Files\SDCC` and Python with numpy and Pillow.
`build/bios.rom` is ours, a few instructions that start it, so that an emulator
needs no Coleco file.

After a change, `python ../bundle.py colecovision` makes the zip again.

## Looking at it

These need Gearcoleco in `../../tools/gear` and Node:

- `play.mjs` - a list of moves through the emulator's pad, and the ticks lost;
- `film.mjs`, then `film.py` - the film, out of a build made with `FILM=`;
- `checks.mjs over|pause|attract|bare|maker|word XXXX|tour 6 57...` - what a game
  alone does not show, and what any cave looks like;
- `where.mjs` - where the time of a picture goes.

## Before changing it

- The same list of moves must end with the same score here and on the computer.
  Nothing outside `core/` may call `rnd()`: a noise did once.
- While the picture is drawn the video chip takes a byte every 28.6 T at best.
  `sprites_up` is faster than that only when the beam is going back up.
  An emulator does not show the mistake, a console would.
- The last 64 bytes of a bank switch banks when read: `pack.py` refuses them.
- Two banks also hold code: `show.c` with the small pictures,
  `sound.c` with the tunes. They run only with their bank in place.

## State

Run in Gearcoleco 1.8.3 only: the short game from the title to the end, and some of
the hundred caves; the others only in the rules, on a computer. **Never tried on a real
console**, nor with a real module.
