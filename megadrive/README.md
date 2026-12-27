# Mega Drive: Axo Neon, a Sea on a Chip

A demo for the SEGA Mega Drive (1988): 68000 at 7.67 MHz, 64 KB of memory, two
planes, 64 colours at once out of 512, an FM chip of six voices. Six scenes and
one song, 2:29, then it begins again. An ordinary cartridge of 1.6 MB.

| Bars | Scene | Pictures a second | Worked out while it runs | Prepared, in the cartridge |
|---|---|---|---|---|
| 0 | The sign over the water | 60 | which line of the sign every line shows: the folding, the reflection | the sign, the night, which tubes are lit |
| 12 | The wave | 60 | a sky colour a line, 20 columns of water, 44 drops, the rider's footing | the pictures of rider and giant |
| 24 | The whirlpool | 15, figures 60 | 16,640 dots looked up one by one in a weave of 64x64 | three lists that say where each dot looks |
| 38 | The solids | about 10, the temple 60 | every corner turned, every face lit, sorted and filled | corners and faces of two models |
| 52 | The bubbles | 60 | 64 bubbles turned in space, one figure into another, the shafts of light | seven figures |
| 66 | The end | 60 | as the wave | the words |

The camera, the figures' paths and the fades are records prepared by `gen/`. The
music is written to the YM2612 and the PSG by the 68000; the Z80 is kept aside.
No video, no recorded sound. Code, pictures and music were made with Claude; the
axolotl and the anglerfish are Axo Neon's. No line of Sega's is included; the
word `SEGA` in the header is what the later consoles look for.

## Building

    sh build.sh                  # code only
    DATA=1 sh build.sh           # reads assets/ again: pictures and song
    ART=1 sh build.sh            # paints assets/ again too (needs ../../axo-neon)
    FROM=3 ONE=1 sh build.sh     # one scene alone, from 0 to 5, over and over
    python shoot.py 700 3000     # looks at some pictures
    python measure.py            # pictures drawn and late ones, scene by scene
    python check.py              # looks for torn pictures, measures the sound
    python film.py               # build/demo.mp4, with the console's own sound

It needs SGDK 2.11 in `../tools/sgdk` (its compiler only, none of its library),
Genesis Plus GX's libretro core in `../tools/gpgx`, Python with numpy and Pillow,
and Blender 5.3 for the film. `build/demo.bin` is the cartridge.

## Before changing it

- Every picture the interrupt runs three things: `hook` (what the chip must get
  while the television is dark), `later` (what the next picture needs), the song.
  `hook` has room for about 6 KB; what is longer makes the first lines late.
- Write `DONE` before telling the interrupt that something is ready: without it
  the compiler may leave the last writes for afterwards. It did, in three scenes.
- Nothing copies `.data`: a variable with a value at its declaration starts at zero.
- `a5` belongs to the lines' interrupt (`-ffixed-a5`).
- `int` is 32 bits: multiply with `MUL`, or it becomes a call ten times slower.
- What is copied by the chip straight from the cartridge must not cross 128 KB:
  `put(..., True)`.
- With columns that rise on their own (the wave), the strip at the left edge takes
  column 19 of both planes, one AND the other: both must stand at the same height.
- A line holds 320 points of figures; the last in the table go missing first.
- The shafts among the bubbles are the console's shadow: all is in shadow but
  where an empty plane is marked as being in front.

## State

Run in Genesis Plus GX only. **Never tried on a real console.**
