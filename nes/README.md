# NES: One Night, One Axolotl

A demo for the Nintendo Entertainment System (1983): 6502 at 1.79 MHz, 2 KB of
memory, four palettes of three colours for the background and four for the
figures. Six scenes and one song, 2:27, then it begins again. 60 pictures a
second throughout. The cartridge is an MMC3 (mapper 4), the board many games of
the console used: 512 KB of program and data, 256 KB of pictures, the most it holds.

| Bars | Scene | Worked out while it runs | Prepared, in the cartridge |
|---|---|---|---|
| 0 | A lake by night; the name arrives from both sides | every line of the name and of the water slides on its own | the picture, 64 tables of waves |
| 14 | The reef, and the giant's chase | far water line by line, reef, a floor in perspective | the plants, three giants |
| 28 | Down its throat | the sway, every four lines | eight pictures of 320x240, 20 a second |
| 42 | The columns | which angle every second line shows: the twist | a line for each of 128 angles |
| 58 | The city | the street: every line's place and colour, from its distance | one still street, the houses |
| 76 | The lake, at dawn | as the first | the words |

The places, figures and colours of every frame are a prepared record of 16 bytes
(`gen/convert.py`). No video, no recorded sound. Code, pictures and music were
made with Claude; the axolotl and the anglerfish are Axo Neon's, painted again
in this console's colours.

## Building

    sh build.sh                # code only
    DATA=1 sh build.sh         # reads assets/ again: pictures and song
    ART=1 sh build.sh          # paints assets/ again too (needs ../../axo-neon)
    python check.py            # the song's registers one by one, and late pictures
    python shoot.py 200 5900   # looks at some frames
    python shoot.py all 8836   # captures every frame, then: python film.py

It needs SDCC 4.6.0, Python with numpy and Pillow, Mesen 2.1.1 in `../tools/mesen`
and Blender 5.3 for the film. `build/demo.nes` is the cartridge.

## Before changing it

- A new scene is laid down in the dark while the NMI goes on with the song.
- The bands with work at every line are counted by hand: 341 cycles every three
  lines. A write to 0x2005 belongs at dot 240-256; `emu.getState()` in Mesen
  tells the dot. `pack.py` refuses a wait that crosses a page.
- No timed band may still be running when the NMI comes: the next picture would
  be prepared inside it. The last interrupt of a picture is stopped for that.
- `.bndry` fills with zeros, and zero is BRK: jump over it.
- Whoever writes to the mapper sets `sel` first; whoever interrupts restores it.
- `live` is what the picture uses, `new` what is being prepared: never mix them.
- Reading 0x2002 to wait for the NMI can lose it. Wait for `frame` to change.
- Background colours change every 16 dots only, and eight figures of 8 dots
  fit on a line; the ninth disappears.
- The film's sound is not a recording of the emulator: `gen/song.py` plays the
  same register writes on a model of the sound chip. `check.py` compares them.

## State

Run in Mesen 2.1.1 only. **Never tried on a real console.**
