# Axo Neon, playable

One small game of Axo Neon for every console of this repository, the oldest
first. Five caves made for it, the last with the giant anglerfish; one player;
the tunes and the pictures are each console's own.

- `core/` - the rules, in C, with no picture and no sound: whole numbers of 16
  bits, no division, sixty ticks a second. A console calls `game_start` and
  `game_tick`, then draws what it finds.
- `caves/` - the five caves as text, and what turns them into C.
- `colecovision/` - 1982, with the Super Game Module. The first one.

## How it is played

Left and right, a button to jump (up through the ledges, too), a button to blow
a bubble. A bubble that touches an enemy holds it; burst the bubble from below,
from above or with the axolotl's back, and the enemy flies off and turns into
fruit. Many at once are worth 500, 1000, 2000, 4000. With jump held the
axolotl rides on bubbles instead of bursting them. Whoever is not burst in
eleven seconds gets out, angry. Bubbles with lightning in them shoot both ways:
only that hurts the giant, and it takes eight.

## Trying the rules without a console

    sh core/try.sh 1 2        # every cave, by seeds (on Linux or WSL, with gcc)

`core/play.c` is a player that looks a few seconds ahead and writes what it held
at each tick. A console that plays that list must end with the same score, to
the point: that is how each one is checked, and how its film is made.

Code, pictures and music were made with Claude. Axo Neon and its characters
belong to bananai.games, where the whole game is free: https://bananai.games
