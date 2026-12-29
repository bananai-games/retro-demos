# Atari Jaguar: Axo Neon (trial scene)

A demo for the Atari Jaguar (1993): a 68000 at 13 MHz that only gives orders, a graphics
processor with a blitter, a sound processor, 2 MB of memory. So far one scene, 1232 pictures,
20.5 seconds: the axolotl swims up a coral canyon, the dark comes, a lantern lights.

Everything solid is real 3D, turned, lit, fogged, sorted and filled while it runs, 20 new
pictures a second (15 where most is on screen).

| Who | What |
|---|---|
| Graphics processor, `src/gpu.s`, 2.5 KB | corners, light, fog, lantern, sorting faces by distance, their lines |
| Blitter | fills each line: shaded, four dots at a time; or from a drawing (the faces' skins) |
| Object processor | sea behind, the 3D picture, bubbles and the lantern's halo, the dusk |
| Sound processor, `src/dsp.s`, 0.5 KB | eleven sampled voices, smoothed, with an echo, 18 kHz stereo |
| 68000, `src/main.c` | where each solid is for the eye, limbs, shoals, letters, the song's changes |

Prepared in the cartridge (0.7 MB): the solids, the canyon's light, the camera's and the axolotl's
paths, the song's changes picture by picture. The figures are Axo Neon's own Blender models with
fewer faces. No video, nothing recorded from anywhere. Made with Claude.

Tried only in an emulator, Virtual Jaguar, with its timing options on; never on a real console,
which may well be slower or show faults the emulator does not.

## Building

    python gen/assets.py         # build/assets.bin, from assets/ and gen/
    python build.py              # build/demo.j64
    python shoot.py 100 700      # looks at some pictures
    python check.py              # late pictures, the sound's level, the notes
    python film.py               # build/demo.mp4

It needs rmac 2.5 in `../tools/rmac`, the 68000 compiler of SGDK 2.11 in `../tools/sgdk`, Virtual
Jaguar's libretro core in `../tools/vjag`, Python with numpy and Pillow. `art/lighter.py` (Blender
5.3) makes the models lighter; `python build.py hues` and `gen/hues.py` measure the machine's hues.
No boot program of Atari's is used: the emulator starts the cartridge by itself.

## Before changing it

- A picture has three television pictures of time. What costs is lines, not dots: about 9000.
  Far things need their own version with few faces (`FAR_...`).
- A solid's list entry is fifteen words; `put()` and the start of `gpu.s` must agree.
- The skins are kept at light 160 and shaded by the difference, which holds in eight bits only
  between -126 and 95.
- Dots of a group of four take their light from the four registers in reverse order. The manuals
  disagree on this: the emulator decided.
- The object processor wears its list out: it is written again at every picture, each object on
  32 bytes, and each must point at where the next really is.
- The sound processor has 1472 clocks a sample. With more voices, check that it keeps up.
