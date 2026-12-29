# Sega Saturn: Axo Neon

A demo for the Sega Saturn (1994): two SH-2 processors at 27 MHz, two video processors, a sound
processor with its own 68000, a CD drive. Six scenes and one song, two minutes and twenty-six
seconds, read from the disc while it plays.

1. The sea at sunset: the axolotl leaps through the arches, and something follows it.
2. Under the surface: jellyfish, shoals, and that something again.
3. The drowned city: four friends over a floor like a mirror.
4. The storm: high waves, lightning, and the kraken with a present.
5. Above the clouds: shapes that turn and change.
6. The feast: everybody on one beach, with fireworks.

30 new pictures a second. Everything solid is real 3D, turned, lit, hazed, sorted and drawn while
it runs. Of 4352 pictures eight come late: five where one scene gives way to the next, on black,
the others in the drowned city. `python check.py` counts them.

| Who | What |
|---|---|
| The two SH-2, `src/main.c` | share the solids out between them: corners, light, haze, poses, faces cut where they meet the water, order |
| VDP1 | draws the faces, quadrilaterals with shaded corners, up to about 1000 a picture; drops, rain, sparks, captions |
| VDP2 | one plane seen in perspective line by line: the sea with its waves, its surface from below, the marble floor, the clouds; the sky in 24-bit colours; reflections and shadows, blended by the machine |
| 68000, `src/ear.c` | plays the notes, 26 voices of 32, on the picture they belong to |
| Sound processor | recorded instruments, 8 and 16 bits, and an echo that goes from side to side |
| CD drive, `src/disc.h` | brings the next scene while the present one plays, 300 KB a second |

Prepared on the disc (4 MB): the solids, the pictures of planes and skies, the instruments and the
notes, and the director's rows, which say for each picture where the camera and every figure are.
The figures are Axo Neon's own Blender models. No video, nothing recorded from anywhere. Made with
Claude.

Tried only in an emulator, Beetle Saturn (Mednafen's), never on a real console. It would not start
on one as it is: `src/boot.s`, a few lines of ours, stands in the place of the maker's own start-up
program, which this repository neither holds nor needs, and brings the demo's program with it (15
KB); the disc has not the header that the maker's program looks for.

## Building

    python gen/assets.py         # build/disc.iso and .cue, from assets/ and gen/
    python build.py              # the start-up memory, with our program
    python shoot.py b1.7 b44     # looks at some pictures, here at bars 1.7 and 44
    python pace.py               # what each picture costs, every other bar
    python check.py              # late pictures, the sound's level, the notes
    python film.py               # build/demo.mp4

`gen/assets.py` goes first: `src/main.c` reads where each scene is on the disc from the file it
writes. It needs Beetle Saturn's libretro core in `../tools/sat`; GCC and binutils for the SH,
Ubuntu's packages `gcc-sh-elf` and `binutils-sh-elf` unpacked in `../tools/sh` and run through WSL
(`make.sh`); the 68000 compiler of SGDK 2.11 in `../tools/sgdk`; Python with numpy and Pillow.

The captions are set in Outfit, under the SIL Open Font License (`assets/OFL-outfit.txt`).

## Where things are

- `gen/scenes.py`: what happens, scene by scene; `gen/stage.py`: how it becomes rows.
- `gen/places.py`: the scenery, the planes and the skies; `gen/figures.py`: who swims in it.
- `assets/song.txt`: the song; `gen/song.py` reads it.
- `gen/assets.py`: colours, sprites, and what goes where on the disc.

## Before changing it

- A picture has two television pictures of time. What costs is the SH-2s' work, not VDP1's: a bar
  that `pace.py` puts over about 1500 needs lighter solids (`lite-...`) or a shorter sight (`far`).
- VDP1 suffers only from faces against the eye, larger than the screen: keep the camera off them.
- Only the present scene's rows stay in the slow memory, at its bottom or at its top in turn; the
  next scene fills the rest. `gen/assets.py` says when two do not fit together.
- The SH-2 has no quick long shifts: `>> 14` takes fourteen instructions, `<< 2 >> 16` a few. That
  is why places are kept in quarters and directions in 256ths.
- The solids are in the fast memory, the director's rows in the slow one.
- What one SH-2 writes the other finds only around the cache (`SHARED`).
- Every interrupt shuts the interrupt controller's mask: `on_blank` opens it again.
- Colour 0 of a plane's or sky's dot is no colour: what is behind shows.
- A blended sprite hides what is under it, solids too: lights go behind them (`sky=1`).
- A mistake that stops the processor leaves its place at 0x06000ff8; `check.py` prints it.
