# Sega Saturn: Axo Neon (trial scene)

A demo for the Sega Saturn (1994): two SH-2 processors at 27 MHz, two video processors, a sound
processor with its own 68000. So far one scene, 1232 television pictures, 20.6 seconds: the
axolotl leaps through the arches of a bay at sunset, and something follows it under the water.

30 new pictures a second. Everything solid is real 3D, turned, lit, sorted and drawn while it runs.

| Who | What |
|---|---|
| The two SH-2, `src/main.c` | share the solids out between them: corners, light, haze, faces cut where they meet the water, order |
| VDP1 | draws the faces, quadrilaterals with shaded corners, about 750 a picture; drops, captions |
| VDP2 | the sea, a plane seen in perspective line by line, with its waves and haze; the sky in 24-bit colours; the shadow under the water and the reflections, blended by the machine |
| 68000, `src/ear.c` | plays the notes, 26 voices of 32, on the picture they belong to |
| Sound processor | recorded instruments, 16 bits, and an echo that goes from side to side |

Prepared in the cartridge (1.5 MB of 2): the solids, the sea's and the sky's pictures, the
instruments, and the director's rows, which say for each picture where the camera and every figure
are. The figures are Axo Neon's own Blender models. No video, nothing recorded from anywhere. Made
with Claude.

Tried only in an emulator, Beetle Saturn (Mednafen's), never on a real console. It would not start
on one as it is: `src/boot.s`, a few lines of ours, stands in the place of the maker's own start-up
program, which this repository neither holds nor needs, and the cartridge has not the header that
program looks for.

## Building

    python gen/assets.py         # build/assets.bin, from assets/ and gen/
    python build.py              # the start-up program and the cartridge, in build/
    python shoot.py b1.7 b6.5    # looks at some pictures, here at bars 1.7 and 6.5
    python pace.py               # what each picture costs, bar by bar
    python check.py              # late pictures, the sound's level, the notes
    python film.py               # build/demo.mp4

It needs Beetle Saturn's libretro core in `../tools/sat`; GCC and binutils for the SH, Ubuntu's
packages `gcc-sh-elf` and `binutils-sh-elf` unpacked in `../tools/sh` and run through WSL
(`make.sh`); the 68000 compiler of SGDK 2.11 in `../tools/sgdk`; Python with numpy and Pillow.

The captions are set in Outfit, under the SIL Open Font License (`assets/OFL-outfit.txt`).

## Before changing it

- A picture has two television pictures of time. What costs is the SH-2s' work, not VDP1's.
- The SH-2 has no quick long shifts: `>> 14` takes fourteen instructions, `<< 2 >> 16` a few. That
  is why places are kept in quarters and directions in 256ths.
- The solids are in the fast memory, the director's rows in the slow one.
- What one SH-2 writes the other finds only around the cache (`SHARED`).
- Every interrupt shuts the interrupt controller's mask: `on_blank` opens it again.
- Colour 0 of a sea's or sky's dot is no colour: what is behind shows.
- A blended sprite hides the haze of the sea under it: lights in the sky go behind the sea.
- A mistake that stops the processor leaves its place at 0x06000ff8; `check.py` prints it.
