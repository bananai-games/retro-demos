# PlayStation: Axo Neon, Thirty-two Bits and a Lot of Triangles

A demo for the PlayStation (1994): a MIPS processor at 33.9 MHz with a unit that
turns corners in space, 2 MB of memory, 1 MB for pictures, a chip that fills
triangles, a sound chip of 24 voices. Six scenes and one song, 2:37, then it begins
again. One program of 594 KB, pictures and sounds included.

| Bars | Scene | How it is made |
|---|---|---|
| 0 | The sign on wet ground | seven letters as solids, a floor lit corner by corner; what the water shows is the picture before, turned upside down and shaken three lines at a time |
| 12 | Over the sea | a net of 22x18 corners that waves, islands, one who rides, two who hang from umbrellas, an anglerfish that leaps |
| 26 | The caves | a tunnel along a way in space; the anglerfish's lamp lights every corner of the rock |
| 40 | The slide | a half pipe with bends, slopes and two loops; from bar 48 the picture before, a little larger, is laid under the riders: speed |
| 55 | The mirror | three shapes with the same corners, one becoming another; which piece of the picture a corner shows depends on the way it looks; trails by the picture before |
| 69 | The feast | four dancers, sea, fire, fireworks, words |

Thirty pictures a second in all six, by the emulator's clock. Every corner is turned
and lit while it runs, every face is sorted. Prepared: the solids, the ways of cave
and slide, the drawings, the song's lists. No video, no recorded sound: the
instruments are short waves computed by `art/sounds.py`, fifteen voices, with the
chip's own hall. Code, solids, pictures and music were made with Claude; the axolotl
and the anglerfish are Axo Neon's; the words are drawn with Outfit (SIL OFL).
Nothing of Sony's is included: the libraries are PSn00bSDK's.

## Building

    python art/models.py         # paints one of the assets again (all in art/)
    python build.py              # assets/ into build/demo.exe
    python build.py 3            # one scene alone, from 0 to 5, over and over
    python shoot.py 700 3000     # looks at some pictures
    python sheet.py 80 4600 150  # one every so many
    python pace.py               # pictures a second, and what one costs
    python check.py              # looks for torn pictures, measures the sound
    python film.py               # build/demo.mp4, with the console's own sound

It needs PSn00bSDK 0.24 in `../tools/psn00b`, PCSX ReARMed's libretro core in
`../tools/cores`, Python with numpy and Pillow, and Blender 5.3 for the film.
`build/demo.exe` is a program for the console, not a disc.

## Before changing it

- The kit's `gte_Set...Matrix` use `t0` and `t1` without saying so, and solids
  vanish: `engine.h` has its own.
- The kit's `SpuWrite` leaves the sound memory empty here: `load` writes it by hand.
- A point can be seen through, when a picture is used again as a drawing, only if it
  was marked when drawn: `begin` asks for that (`0xe6000001`). Without it a half
  picture covers all.
- The nearest row of a sea or a floor stops just in front of the eye (`from`): a
  piece with a corner behind the eye is left out, and would leave a hole.
- A picture must be ready in two darks. The feast takes 1.95 and the sea at its worst
  2.02: something new there means something less.
- The pictures live at the left of the memory, 256 lines apart, so that each begins
  where a page of drawings begins.

## State

Run in PCSX ReARMed only, with its own stand-in for the console's program (no Sony
BIOS). It does not count the time the drawing chip takes to fill, so a real console
may draw fewer pictures a second. **Never tried on a real console.**
