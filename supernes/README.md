# Super Nintendo: Axo Neon, Sixteen Bits and One Chip More

A demo for the Super Nintendo (1990): a 65C816 at 3.58 MHz, 128 KB of memory, 256
colours at once out of 32,768, a sound chip of eight voices with a memory of its
own. The cartridge holds 2 MB and a **Super FX 2**, the processor at 21 MHz that
some cartridges of 1995 carried. Six scenes and one song, 2:33, then it begins again.

| Bars | Scene | Pictures a second | Worked out while it runs | Prepared, in the cartridge |
|---|---|---|---|---|
| 0 | The sign over the aurora | 60 | which line of the sign every line shows, the reflection | the sign, how it turns and comes near |
| 12 | Over the islands | 60 | the plane, line by line, by the Super FX | the world, the way the eye goes |
| 26 | The abyss | 60 | two circles of light cut out of the ruins, by the Super FX | the ruins, the chase |
| 40 | The valley | about 20 | 128 rays over 256x256 columns, by the Super FX | heights and colours |
| 54 | The solids | 30 and 20 | every slice filled, with a drawing on it or plain, by the Super FX | the solids already turned, sorted and cut into slices |
| 68 | The beach | 60 | the see-through tide, the waving words | the beach, the words |

The camera, the figures' paths and the fades are records prepared by `gen/`. No
video, no recorded sound: the instruments are short waves computed by
`art/sounds.py`, played by a driver of our own on the SPC700. Code, pictures and
music were made with Claude; the axolotl and the anglerfish are Axo Neon's. The
words are drawn with Outfit (SIL OFL). No line of Nintendo's is included.

## Building

    python build.py              # assets/ into build/demo.sfc
    python build.py valley       # one scene alone, over and over
    python art/world.py          # paints one of the assets again (all in art/)
    python shoot.py 700 3000     # looks at some pictures
    python check.py [snes9x]     # looks for torn pictures, measures the sound
    python film.py               # build/demo.mp4, with the console's own sound

It needs asar in `../tools`, bsnes's and snes9x's libretro cores in `../tools/cores`,
Python with numpy and Pillow, and Blender 5.3 for the film.

## Before changing it

- While the Super FX draws the cartridge is its own: the program runs from the
  console's memory, and the HDMA tables must be there too. bsnes shows the
  mistake, snes9x does not: check in bsnes.
- The dark interrupt pauses the chip by clearing `$303A` and gives it back. What
  the chip cannot finish in the dark it does during the picture, for the next one.
- Set `$3034` before every start of the chip.
- The dark interrupt and the main program must not share variables.
- A line holds 32 figures and 34 cells: `Shows.add` drops the farthest first.
- The sound chip's volume is `$54`: at `$60` some samples were cut.

## State

Run in bsnes and snes9x. **Never tried on a real console.**
