# Mega Drive: a trial scene

One scene of 22 seconds for the SEGA Mega Drive (1988): an axolotl surfs at
sunset, night falls, a giant anglerfish leaps three times, the sun is back.
320x224, 60 pictures a second, 12 bars of music, then it begins again. The
cartridge is 896 KB.

| What is seen | Worked out while it runs | Prepared, in the cartridge |
|---|---|---|
| The sky | a new colour at every line of the sky | 19 lists of colours, from day to night |
| The sea | every line slides on its own; the far water ripples | the picture |
| The wave | 20 columns rise and fall on their own, the lower lines run faster | the picture, the height of its crest |
| The rider | stands on the crest, leans with its slope | 33 pictures of 64x64 |
| The giant | goes behind the wave | 58 pictures of 144x144 |
| The spray | up to 44 drops, each with its weight | four sizes |

The rider's jumps and the giant's leaps are a record of 18 bytes a picture. The
music plays on the YM2612 (six voices) and the PSG, written by the 68000; the
Z80 is kept aside. No video, no recorded sound. Code, pictures and music were
made with Claude; the axolotl and the anglerfish are Axo Neon's.

## Building

    sh build.sh                  # code only
    DATA=1 sh build.sh           # reads assets/ again: pictures and song
    ART=1 sh build.sh            # paints assets/ again too (needs ../../axo-neon)
    python shoot.py 200 744      # looks at some frames
    python measure.py            # late pictures, and how much of each is used
    python shoot.py all 1365     # captures picture and sound, then: python film.py

It needs SGDK 2.11 in `../tools/sgdk` (its compiler only, none of its library),
Genesis Plus GX's libretro core in `../tools/gpgx`, Python with numpy and Pillow,
and Blender 5.3 for the film. `build/scene.bin` is the cartridge.

## Before changing it

- Nothing copies `.data`: a variable with a value at its declaration starts at zero.
- `a5` belongs to the sky's interrupt (`-ffixed-a5`): saving a register at every
  line cost some 15 lines of time a picture.
- With columns that rise on their own, the strip at the left edge takes column 19
  of both planes, one AND the other. Both edges of the wave rest at 160 and the
  sky stands at 160, so the strip is right.
- A line holds 320 points of figures. Rider and giant come first in the table, the
  drops last: it is they who go missing.
- What goes to video memory in the blank is counted: one rider, or half a giant.
- The film's sound is the emulated console's own.

## State

Run in Genesis Plus GX only: one late picture, the first, in the dark. **Never
tried on a real console.**
