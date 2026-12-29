# Nintendo 64: Axo Neon

A trial scene for the Nintendo 64 (1996), twenty seconds: the island in the sky. The axolotl glides
among floating islands at dawn, goes through a waterfall, comes out of it wet and shiny, and lands
on an island that a whale carries on its back.

30 new pictures a second, 320 by 240, 32-bit colours. Everything is real 3D, turned, lit, hazed and
drawn while it runs: smooth pictures on the solids, exact depth, true transparency, reflections of
the sky on the wet skin.

| Who | What |
|---|---|
| The processor, `src/main.c` | reads the director's row for each picture, places the solids, mixes the whale's two poses, plays the notes |
| RSP | turns and lights up to about 7000 faces a picture (libdragon's magma), mixes the 28 voices |
| RDP | paints them, with haze, transparency and smooth edges |

On the cartridge (2 MB): the solids, their pictures, the recorded instruments, the notes, and the
rows. It wants the Expansion Pak. The figures are Axo Neon's own Blender models; the islands and the
whale are made by `gen/places.py`. No video, nothing recorded from anywhere. Made with Claude.

Tried only in an emulator, ares, never on a real console. There no picture comes late, and the
slowest takes 31 of its 33 thousandths of a second; but ares does not count the RDP's time. By our
own reckoning (`check.py`) it paints 2.3 screens a picture, and 5 when the whale comes out of the
mist: there a real console might slow down.

## Building

    python gen/assets.py         # build/assets.bin, from assets/ and gen/
    python build.py              # build/demo.z64
    python shoot.py b1.7 b9      # looks at some pictures, here at bars 1.7 and 9
    python pace.py               # plays it once: late pictures, and what each costs
    python build.py talk         # the same with the kit's messages on, in build/ares.log; then
    python weigh.py 0 8          # what each solid costs the RSP at those bars
    python check.py              # every picture, the sound's level, how much there is to paint
    python film.py               # build/demo.mp4

It needs libdragon's preview branch and its Windows toolchain in `../tools/n64/tc`, `n64tool` built
for Linux in `../tools/n64/host` and run through WSL, ares 148 in `../tools/n64/ares`, Python with
numpy and Pillow, and Blender for the film.

ares has no way to be asked for a picture, so `shoot.py` reads its memory from outside, where the
demo leaves word (`Link` in `src/main.c`), and does itself what the video chip does to the edges.

The captions are set in Outfit, under the SIL Open Font License (`assets/OFL-outfit.txt`).

## Before changing it

- One picture's name, one load: faces are grouped by the name of their picture. Loading it again
  for every face once cost 40 of the 74 thousandths of a second.
- The kit wants the direction in which light travels, not where the sun is.
- A new voice of the kit's mixer begins at full volume: it is set to nothing first.
- Corners are kept in eighths, in 16 bits: no solid may reach beyond 4095.
