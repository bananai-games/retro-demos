# GameCube: Axo Neon

A demo for the GameCube (2001). Six scenes and one song, two minutes and thirty-three seconds: a treasure map, and the way home.

1. The sunken galleon: through the skin of the sea, down to a wreck that a kraken holds, and into its hold full of gold.
2. The river in the jungle: four friends on a log, a moray under the water, a waterfall.
3. The temple of mirrors: a ray of sun goes from shield to shield, until the gold wakes up.
4. The haunted house: one torch, shadows as tall as the wall, and a lantern that is not a lantern.
5. The mountain of ice: a sledge by the northern light, and something that sleeps in the ice.
6. The feast of the lanterns: home, at dusk, with four hundred lights, fireworks and the whole cast.

60 new pictures a second, 640 by 480, one line after the other (480p). Everything is real 3D, drawn while it runs.

| Who | What |
|---|---|
| Gekko, the main processor, `src/main.c` | reads the director's row for each picture, moves the sea's skin, bends the kraken's eight arms, mixes the figures' poses, and moves fish, lanterns, sparks and bubbles |
| Gekko again, `src/song.c` | mixes the song's voices, 32000 times a second, with its echo; under water it sounds muffled |
| Flipper, the graphics chip | places and lights every corner, with three lamps; its TEV puts up to eleven steps together for each point |
| The disc, `src/disc.c` | gives the director's rows, 66 MB, while the demo plays; the next scene comes in while this one ends |

- **Shadows**: first the scene is drawn as the sun sees it, and only the distances are kept. Then every point asks whether something was nearer to the sun. In the haunted house it is the torch that looks, so what is near to it throws a great shadow.
- **Light through water and leaves**: two pictures slide one over the other, only where the sun gets.
- **The sea's skin**: what is behind it is copied and bent by the ripples. From below, the sky fits in a round window and the rest is a mirror, as in real water.
- **Mirrors**: for the marble, the frozen lake and the still water, what stands on them is drawn once more, upside down.
- **Gold**: the room is drawn once more, small, as seen from the gold; goblets, columns and statues show that picture.

The figures are Axo Neon's own Blender models: the four axolotls, its nine enemies and its four giants, taken with their skins
from `../dreamcast/assets`, as the recorded instruments are. All the rest is made by the scripts in `gen/`. No video. Made with Claude.

Tried only in an emulator, Dolphin, never on a real console. There, left to run by itself, all 9184 pictures come in time. In the
one picture in sixteen that was measured (`python pace.py`) the main processor takes at most 11.9 ms of the 16.7 there are. Dolphin
does not count its waits for memory, nor how long Flipper takes, which is not known: the jungle, with more than two hundred thousand
corners a picture, would probably be slower on a real console.

## Building

    python build.py              # build/demo.iso, the disc; "2 5" makes only those scenes again, "code" none, "song" the song
    python shoot.py b2.5 4:6     # looks at some pictures, here at bar 2.5 of 82 and at bar 6 of the fourth scene
    python pace.py               # what the pictures cost, by scene; "run" plays the demo and counts who comes late
    python film.py               # the emulator records build/film.avi and build/film.wav
    blender -b --factory-startup -P gen/cut.py -- 9184      # build/demo.mp4

It needs devkitPPC with libogc in `../tools/gc/root` (here unpacked from devkitPro's image `devkitpro/devkitppc`, 20261102), run
through WSL with the paths of `../tools/gc/env.sh`; Dolphin 2612 in `../tools/gc/dolphin`, without any file of the console's own;
Python with numpy and Pillow; Blender for the film.

## Where things are

- `gen/act1.py` to `gen/act6.py`: what happens; `gen/galleon.py`: the wreck and the gold. The cast and how it moves come from `../playstation2/gen/world.py`.
- `gen/director.py`: a row for each picture; `gen/looks.py`: the pictures; `gen/gx.py`: solids, pictures and orders as the GX reads them; `gen/data.py`: puts everything together.
- `src/boot.c`: the first thing the console runs from the disc, our own; `gen/disc.py`: the disc.
- `gen/song.py` and `assets/song.txt`: the song, 82 bars.

## Before changing it

- What all scenes share is loaded once (4.4 MB); each scene's own part must fit twice beside it, for two are in memory while one gives way to the next.
- A row never crosses from a block of 128 KB into the next; the ring in `src/disc.c` holds fourteen of them.
- A square that must face the eye is seen only from the side where its corners go round against the clock.
