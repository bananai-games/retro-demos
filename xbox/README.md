# Xbox: Axo Neon

A trial scene for the Xbox (2001): the city of neon in the rain, twenty seconds. Four axolotls run under their umbrellas along a wet
street that shows all its signs again, upside down; the nine enemies come after them, a moray comes out of a manhole, a king crab
stands in the way under the lantern of a flying anglerfish, and a kraken holds the tower.

60 new pictures a second, 640 by 480. Everything is real 3D, drawn while it runs.

| Who | What |
|---|---|
| The main processor, a Pentium III, `src/main.c` | reads the director's row for each picture and writes the orders for the graphics chip, with no library in between; bends the kraken's arms |
| The same, `src/song.c` | mixes the song's voices, 48000 times a second, with its echo |
| NV2A, the graphics chip: its programs for corners, `gen/vsh.py` | place every corner, mix the figures' poses, bend the soft arms, light with four lamps, find where the street is, and make the rain fall |
| NV2A again: its combiners | work out the light of every single point, in up to seven steps |

- **Light on each point**: how a point looks is kept exact by a cube of directions, so the great light and what shines are worked out for each point and not only at the corners.
- **Shadows**: first the scene is drawn as the light sees it, 1024 by 1024, and only the distances are kept.
- **The wet street**: the city is drawn once more, upside down; the street shows that picture, bent by the rings of the drops, more where there are pools and where one looks at it flat.
- **Glow**: what is bright is copied small, spread, and put back on top.

The figures are Axo Neon's own Blender models: the four axolotls, its nine enemies and its four giants, taken with their skins
from `../dreamcast/assets`, as the recorded instruments and the font (Outfit, SIL OFL) are. All the rest is made by the scripts in
`gen/`. No video. Made with Claude.

It starts from a flash ROM of our own (`src/start.S`): nothing of Microsoft's is in it, or is needed to try it. Tried only in an
emulator, xemu, never on a real console, where it would need another way to start. There, left to run by itself for
eighteen seconds, 2 of 1080 pictures came late; the main processor's work was heaviest at 10.0 ms of the 16.7 there are. xemu does not count how long the graphics chip takes, which is not known.

## Building

    python build.py              # build/flash.bin and build/demo.iso; "code" only the first, "data" only the second
    python shoot.py b2.5 b7      # looks at some pictures, here at bars 2.5 and 7 of 11, in build/shots.png
    python film.py               # build/demo.mp4, read one picture at a time together with its piece of the song
    python film.py run           # leaves the demo alone and counts the pictures that come late

It needs gcc for 32 bits, run through WSL; xemu 0.8.141 in `../tools/xbox/xemu`, without any file of the console's own; Python with
numpy and Pillow; Blender for the film.

## Where things are

- `gen/city.py`: the city and what happens in it. The cast and how it moves come from `../playstation2/gen/world.py`.
- `gen/director.py`: a row for each picture; `gen/looks.py`: the pictures; `gen/nv.py`: solids and pictures as the chip reads them; `gen/data.py`: puts everything together.
- `gen/tune.py` and `assets/song.txt`: the song. `src/disc.c`: the drive, asked directly.

## Before changing it

- The chip holds 136 instructions for corners and the programs together have 402: each is loaded when it is needed.
- An operand that an instruction does not use must still name a register, or xemu stops.
- What a corner does not carry keeps its last value: a figure without a second pose must be given zeros.
- xemu must use its Vulkan renderer: with the other one the map of the shadows goes back and forth through the memory.
