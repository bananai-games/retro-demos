# GameCube: the sunken galleon

A trial scene for the GameCube (2001), twenty seconds: from a raft in the sun through the surface of the sea, down to a
galleon that a kraken holds in its arms, and into its hold full of gold.

60 new pictures a second, 640 by 480, one line after the other (480p). Everything is real 3D, drawn while it runs.

| Who | What |
|---|---|
| Gekko, the main processor, `src/main.c` | reads the director's row for each picture, moves the sea's skin, bends the kraken's eight arms, mixes the figures' poses, and moves five hundred fish and the small bubbles |
| Gekko again, `src/song.c` | mixes the song's voices, 32000 times a second, with its echo; under water it sounds muffled |
| Flipper, the graphics chip | places and lights every corner, with three lamps; its TEV puts up to eleven steps together for each point |

- **Shadows**: first the scene is drawn as the sun sees it, and only the distances are kept. Then every point asks whether something was nearer to the sun.
- **Light of the waves**: two pictures of bright threads slide one over the other, only where the sun gets.
- **The sea's skin**: what is behind it is copied and bent by the ripples. From below, the sky fits in a round window and the rest is a mirror, as in real water.
- **Gold**: the hold is drawn once more, small, as seen from the heap; goblets, crowns and coins show that picture.

The figures are Axo Neon's own Blender models: the four axolotls, its nine enemies and its four giants, taken with their skins
from `../dreamcast/assets`, as the recorded instruments are. The galleon and all the rest are made by the scripts in `gen/`. No video.
Made with Claude.

Tried only in an emulator, Dolphin, never on a real console. There, left to run by itself, all 1232 pictures come in time. In the
one picture in eight that was measured (`python pace.py`) the main processor takes at most 9.3 ms of the 16.7 there are. Dolphin does
not count its waits for memory, nor how long Flipper takes, which is not known: a real console would probably be slower in places.

## Building

    python build.py              # build/demo.dol; "code" keeps scene and song as they are
    python shoot.py b2.5 b9      # looks at some pictures, here at bars 2.5 and 9 of 11
    python pace.py               # what the pictures cost, and how many come late
    python film.py               # the emulator records build/film.avi and build/film.wav
    blender -b --factory-startup -P gen/cut.py -- 1232      # build/demo.mp4

It needs devkitPPC with libogc in `../tools/gc/root` (here unpacked from devkitPro's image `devkitpro/devkitppc`, 20261102), run
through WSL with the paths of `../tools/gc/env.sh`; Dolphin 2612 in `../tools/gc/dolphin`, without any file of the console's own;
Python with numpy and Pillow; Blender for the film.

## Where things are

- `gen/scene.py`: what happens; `gen/galleon.py`: the wreck, the gold and the bottom of the sea. The cast and how it moves come from `../playstation2/gen/world.py`.
- `gen/gx.py`: solids, pictures and orders as the GX reads them; `gen/data.py`: puts everything together.
- `gen/song.py` and `assets/song.txt`: the song, 11 bars.
