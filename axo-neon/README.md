# Axo Neon, playable

One small game of Axo Neon for every console of this repository, the oldest
first. The whole game's own hundred caves, made to fit, with the giant
anglerfish in 25, 50, 75 and 100; a short game of five; one player, or two at
once where the console allows it; the tunes and the pictures are each console's
own.

- `core/` - the rules, in C, with no picture and no sound: whole numbers of 16
  bits, no division, sixty ticks a second. A console calls `game_start` and
  `game_tick`, then draws what it finds.
- `caves/` - the caves as text: `hundred.txt`, made by `convert.py` out of the
  whole game's, and `caves.txt`, the short game. `caves.py` turns them into C.
- `colecovision/` - 1982, with the Super Game Module. The first one.
- `nes/` - 1985, for one or two at once. Being made.

## How it is played

Left and right, a button to jump (up through the ledges, too), a button to blow
a bubble. A bubble that touches an enemy holds it; burst the bubble from below,
from above or with the axolotl's back, and the enemy flies off and turns into
fruit. Many at once are worth 500, 1000, 2000, 4000. With jump held the
axolotl rides on bubbles instead of bursting them. Whoever is not burst in
eleven seconds gets out, angry. Bubbles with lightning in them shoot both ways:
only that hurts the giant, and it takes eight.

Urchins hunt, crabs charge, jellyfish swim slantwise, pufferfish hop. Who falls
through a hole in the floor comes in again from above. Every fifth cave gives a
password of four letters.

## Trying the rules without a console

    sh core/try.sh 1          # every cave, with that seed (on Linux or WSL, with gcc)

Every cave has been finished so. That says it can be done, not that it is fun.

`core/play.c` is a player that looks a few seconds ahead and writes what it held
at each tick. A console that plays that list must end with the same score, to
the point: that is how each one is checked, and how its film is made.

Code, pictures and music were made with Claude. Axo Neon and its characters
belong to bananai.games, where the whole game is free: https://bananai.games
