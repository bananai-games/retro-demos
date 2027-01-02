# Axo Neon for the NES

1985, the second console. For one player or two at once, on an MMC3 cartridge.
Being made: the caves can be played; the giant, the passwords and the last
screen are still to come.

Left and right, A to jump, B to blow a bubble, START to pause. On the title
SELECT chooses one or two players.

    sh build.sh                 # build/axo-neon.nes; FROM=4 begins at the fifth cave

Needs SDCC 4.6 and Python with numpy, Pillow. The compiler's own 6502 library is
not used: `src/lib.s` takes its place, and `gen/zero.py` shares out the zero page
between the modules.

- `look.py` - presses buttons in Mesen and keeps the pictures asked for.
- `check.py` - a recorded game on the cartridge and on this computer, tick by
  tick, and how long each picture took.
- `film.py` - a film of a cartridge, with the sound made from what was written
  to the sound chip.

Seen in an emulator only, not yet on a console.
