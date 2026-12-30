# Dreamcast: Axo Neon

A demo for the Dreamcast (1998). Six scenes and one song, two minutes and twenty-nine seconds, one
summer day in a town by the sea.

1. The run over the roofs: from terrace to terrace, down to the harbour.
2. The market: a cart without brakes goes down the street, to the melons, and the giant crab after it.
3. The wreck: under water, to a sunken ship where a moray lives; a great manta shows the way, an anglerfish waits at the gate.
4. The temple in the rock: one torch, and somebody has been asleep there for a long time.
5. The train: over the sea at sunset, with the kraken beside it and a giant of stone running after it.
6. The feast: lanterns, fireworks, and everybody dances: the four friends, the enemies, the giants.

60 new pictures a second, 640 by 480. Everything is real 3D, drawn while it runs.

| Who | What |
|---|---|
| SH-4, `src/main.c` | reads the director's row for each picture, places and lights the solids, draws out the shadows, sends it all to the PowerVR |
| PowerVR 2 | sorts and paints: textures with mipmaps, haze, transparency, reliefs on tiles, stones and plaster (bump mapping), and shadows as volumes, which fall right on whatever they meet |
| AICA | plays the song's voices |
| The disc | gives the next scene while one plays: they do not fit in memory together, and nobody notices |

Scenery under the sun is lit beforehand, corner by corner; who moves is lit while it runs. In the
temple nothing is lit beforehand: the torch lights stone and reliefs as it goes, and every shadow turns
round it. The figures are Axo Neon's own Blender models: the four axolotls, its nine enemies and its four
giants, up to 4000 triangles each, in two poses the processor mixes; the giant of stone is an axolotl cut in
rock. Their skins, and the larger pictures, are kept as the PowerVR unpacks them while it paints, an eighth
of their size; without that they would not fit. All the rest is made by the
scripts in `gen/`. No video. Made with Claude.

Tried only in an emulator, Flycast, never on a real console. There, of 8960 pictures 23 are never shown,
half of them in the temple (`python pace.py`); the processor takes 10 to 15 ms a picture
on average, of the 16.7 there are. But Flycast does not count in full the waits for memory nor the time
the PowerVR takes to paint, so a real console might be slower.

## Building

    python build.py              # build/demo.gdi, the disc; "code" keeps the scenes as they are, "2 5" makes only those
    python shoot.py b1.7 b9      # looks at some pictures, here at bars 1.7 and 9 of 80
    python pace.py               # plays it once: by scene, late pictures and what they cost
    python check.py              # every picture, and the sound's level
    python film.py               # build/demo.mp4

It needs KallistiOS 2.2.2 built in `../tools/dc/kos` with its SH-4 compiler (GCC 15.1) in
`../tools/dc/sh-elf`, both run through WSL; Flycast's libretro core in `../tools/dc/flycast`, which needs
no original BIOS; Python with numpy and Pillow; Blender for the film.

Built with [KallistiOS](https://github.com/KallistiOS/KallistiOS). The captions are set in Outfit, under
the SIL Open Font License (`assets/OFL-outfit.txt`).

## Where things are

- `gen/scene1.py` to `gen/scene6.py`: what happens; `gen/stage.py`: how it becomes rows, one every two pictures.
- `gen/town.py`, `gen/places.py`: houses, trees, boats, gulls, the giant, skies; `gen/figures.py`: the axolotls; `gen/cast.py`: the enemies and the giants; `gen/pictures.py`: textures.
- `assets/song.txt`: the song; `gen/song.py` reads it. `gen/disc.py`: how the disc is laid out.
- `art/originals.py`: takes the figures out of Axo Neon's Blender files.

## Before changing it

- Memory for a texture is reserved in whole blocks of 32 bytes, as it is uploaded, or the PowerVR's lists get spoilt.
- Depths are multiplied by `DEEP`, or what is far lies behind the PowerVR's background.
- A shadow's volume ends with an empty face: Flycast does not count the last one.
- Flycast's sorting by pixel loses the reliefs where something transparent stands before them: `flycast.py` sorts by triangle.
- Between two rows the demo puts everybody half way: `Scene.packed` tells who is who in the next row.
- Two scenes share the memory, one at its bottom and one at its top: `gen/disc.py` stops if they do not fit.
- What is lit by the demo has no colours of its own at its corners: `Data.paint` puts them on a picture.
