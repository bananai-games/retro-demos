# Dreamcast: Axo Neon

A demo for the Dreamcast (1998). For now one trial scene of twenty seconds, "The run over the roofs": an
axolotl runs over a town by the sea, jumps from roof to roof, bounces on an awning, dives into the
harbour and lands in a boat with its friends.

60 new pictures a second, 640 by 480. Everything is real 3D, drawn while it runs.

| Who | What |
|---|---|
| SH-4, `src/main.c` | reads the director's row for each picture, places and lights the solids, draws out the shadows, sends it all to the PowerVR |
| PowerVR 2 | sorts and paints: textures with mipmaps, haze, transparency, reliefs on tiles, stones and plaster (bump mapping), and shadows as volumes, which fall right on whatever they meet |
| AICA | plays the song's voices |

The town is lit beforehand, corner by corner; who moves is lit while it runs. The figures are Axo
Neon's own Blender models; all the rest is made by the scripts in `gen/`. No video. Made with Claude.

Tried only in an emulator, Flycast, never on a real console. There 1231 of the 1232 pictures are shown
(`python check.py`). The processor takes 10 ms a picture on average and 17.5 at most (`python pace.py`),
of the 16.7 there are; but Flycast does not count in full the waits for memory nor the time the PowerVR
takes to paint, so a real console might be slower.

## Building

    python build.py              # build/demo.elf; "python build.py code" keeps the assets as they are
    python shoot.py b1.7 b9      # looks at some pictures, here at bars 1.7 and 9
    python pace.py               # plays it once: late pictures, and what each costs
    python check.py              # every picture, and the sound's level
    python film.py               # build/demo.mp4

It needs KallistiOS 2.2.2 built in `../tools/dc/kos` with its SH-4 compiler (GCC 15.1) in
`../tools/dc/sh-elf`, both run through WSL; Flycast's libretro core in `../tools/dc/flycast`, which needs
no original BIOS; Python with numpy and Pillow; Blender for the film.

Built with [KallistiOS](https://github.com/KallistiOS/KallistiOS). The captions are set in Outfit, under
the SIL Open Font License (`assets/OFL-outfit.txt`).

## Where things are

- `gen/scene1.py`: what happens; `gen/stage.py`: how it becomes rows, one a picture.
- `gen/town.py`: houses, trees, boats, gulls; `gen/figures.py`: the axolotls; `gen/pictures.py`: textures.
- `assets/song.txt`: the song; `gen/song.py` reads it.
- `art/originals.py`: takes the figures out of Axo Neon's Blender files.

## Before changing it

- Memory for a texture is reserved in whole blocks of 32 bytes, as it is uploaded, or the PowerVR's lists get spoilt.
- Depths are multiplied by `DEEP`, or what is far lies behind the PowerVR's background.
- A shadow's volume ends with an empty face: Flycast does not count the last one.
- Flycast's sorting by pixel loses the reliefs where something transparent stands before them: `flycast.py` sorts by triangle.
