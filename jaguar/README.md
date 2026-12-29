# Atari Jaguar: Axo Neon

A demo for the Atari Jaguar (1993): a 68000 at 13 MHz that only gives orders, a graphics
processor with a blitter, a sound processor, 2 MB of memory. Six scenes and one song, two minutes
and twenty-five seconds; then it starts again.

1. The canyon: the axolotl arrives, the dark comes, a lantern lights.
2. The tunnel: a chase lit only by the anglerfish's lamp.
3. The drowned city: four friends among the columns.
4. The abyss: jellyfish, and the kraken with a present.
5. The crystals: shapes that turn and change.
6. The feast: everybody on one stage, with fireworks.

Everything solid is real 3D, turned, lit, fogged, sorted and filled while it runs: 20 new pictures
a second most of the time, 15 with the kraken and through most of the feast, 12 in the last bars,
with everybody and the letters on screen. `python pace.py` measures it bar by bar.

| Who | What |
|---|---|
| Graphics processor, `src/gpu.s`, 2.5 KB | corners, light, fog, lamp, sorting faces by distance, their lines |
| Blitter | fills each line: shaded, four dots at a time; or from a drawing (the faces' skins) |
| Object processor | sea behind, the 3D picture, bubbles, sparks and captions, the dusk between scenes |
| Sound processor, `src/dsp.s`, 0.5 KB | eleven sampled voices, smoothed, with an echo, 18 kHz stereo |
| 68000, `src/main.c` | reads the director's rows, places each solid for the eye, lists the objects |

Prepared in the cartridge (3.1 MB of 4): the solids, the still light of the scenery, the seas
behind, and the director's rows, which say for each picture where the camera, the lamp and every
figure are; the song's changes too. The figures are Axo Neon's own Blender models with fewer
faces, and fewer still when far. No video, nothing recorded from anywhere. Made with Claude.

Tried only in an emulator, Virtual Jaguar, with its timing options on; never on a real console,
which may well be slower or show faults the emulator does not.

## Building

    python gen/assets.py         # build/assets.bin and more.bin, from assets/ and gen/
    python build.py              # build/demo.j64
    python shoot.py 2:5.5 5:14   # looks at some pictures: scene 2 at bar 5.5, scene 5 at bar 14
    python pace.py               # how long each picture stays, bar by bar
    python check.py              # late pictures, the sound's level, the notes
    python film.py               # build/demo.mp4

It needs rmac 2.5 in `../tools/rmac`, the 68000 compiler of SGDK 2.11 in `../tools/sgdk`, Virtual
Jaguar's libretro core in `../tools/vjag`, Python with numpy and Pillow. `art/lighter.py` (Blender
5.3) makes the models lighter; `python build.py hues` and `gen/hues.py` measure the machine's hues.
No boot program of Atari's is used: the emulator starts the cartridge by itself.

The captions are set in Outfit, under the SIL Open Font License (`assets/OFL-outfit.txt`).

## Where things are

- `gen/scenes.py`: what happens, scene by scene; `gen/stage.py`: how it becomes rows.
- `gen/places.py`, `gen/world.py`: the scenery; `gen/figures.py`: who swims in it.
- `assets/song.txt`: the song; `gen/song.py` reads it.
- `build.py`: the memory map.

## Before changing it

- A picture has three television pictures of time. What costs is lines, not dots: about 9000.
  Far things need their own version with few faces (`FAR_...`, `lite-...`).
- A solid's list entry is sixteen long words; `put()` and the start of `gpu.s` must agree.
- The skins are kept at light 160 and shaded by the difference, which holds in eight bits only
  between -126 and 95.
- Dots of a group of four take their light from the four registers in reverse order. The manuals
  disagree on this: the emulator decided.
- The object processor wears its list out: it is written beside once a picture and copied at every
  television picture. Each object is on 32 bytes, and each must point at where the next really is.
- The sound processor has about 1470 clocks a sample. With more voices, check that it keeps up.
- One scene can be started alone: `shoot.py` writes its first row at 0x408 of the cartridge.
- Scripts that rebuild `build/demo.*` must not run together.
