# NES: One Scene, on Trial

The trial scene of a demo for the Nintendo Entertainment System (1983): 6502 at
1.79 MHz, 2 KB of memory, four palettes of three colours for the background and
four for the figures. 22 seconds, then it begins again: an axolotl swims through
a reef, it gets dark, and a giant anglerfish chases it on the beat.

It is a cartridge of 64 KB of program and 32 KB of pictures on an MMC3 board
(mapper 4), the one many games of the console used. 60 pictures a second.

- **Worked out while it runs**: the reef sliding at three depths, the floor in
  perspective (each line slides on its own), the figures, the bubbles, the music.
- **Prepared, in the cartridge**: the pictures, the story frame by frame, the
  palettes of each moment, the song as chip registers.

No video, no recorded sound. Code, pictures and music were made with Claude; the
axolotl and the anglerfish are Axo Neon's, painted again in this console's colours.

## Building

    sh build.sh                # code only
    DATA=1 sh build.sh         # reads assets/ again: pictures and song
    ART=1 sh build.sh          # paints assets/ again too (needs ../../axo-neon)
    python shoot.py 200 800    # looks at some frames
    python shoot.py all 1346   # captures every frame, then: python film.py

It needs SDCC 4.6.0, Python with numpy and Pillow, Mesen 2.1.1 in `../tools/mesen`
and Blender 5.3 for the film. `build/scene.nes` is the cartridge.

## Before changing it

- The far band (lines 0-63) and the floor (192-239) are counted by hand, cycle by
  cycle: a write that comes early or late falls in the middle of a visible line.
- Background colours change every 16 dots only: move a figure's picture and its
  colours fall on other borders. `paint.py` looks for the best place.
- Eight figures of 8 dots a line at most; the ninth disappears.
- The film's sound is not a recording of the emulator: `gen/song.py` plays the
  same register writes on a model of the sound chip. The writes of the running
  cartridge were compared with it and are identical.

## State

Run in Mesen 2.1.1 only. **Never tried on a real console.**
