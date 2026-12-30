# PlayStation 2: Axo Neon

A trial scene for the PlayStation 2 (2000), twenty seconds: the storm of bubbles. Four axolotls on a
raft, their nine enemies caught in soap bubbles, the moray and the anglerfish that leap over the waves,
the kraken that rises behind them, and three thousand bubbles that carry everybody up, the giant crab
too, into the dawn.

60 new pictures a second, 640 by 480, one line after the other (480p). Everything is real 3D, drawn
while it runs.

| Who | What |
|---|---|
| Emotion Engine, `src/main.c` | reads the director's row for each picture, bends the kraken's eight arms, moves rain and bubbles, and writes a list that the DMA follows by itself |
| VU0 | the sea: seven waves turn every corner of the water in a circle, four corners at a time |
| VU1, `gen/micro.py` | places, mixes and lights every corner of the figures, and hands the triangles to the GS; seven small programs |
| Graphics Synthesizer | paints: foam and glitter over the water, gloss on wet skins, bubbles that bend what is behind them, glow round what shines |
| I/O processor and SPU2, `iop/song.c` | play the song by themselves, with the chip's own echo |

The raft floats on the same waves that are drawn: `gen/storm.py` reckons them with the same numbers. The
pictures do not all fit in the GS's 4 MB, so they are sent again whenever they are needed, in the
middle of drawing. The figures are Axo Neon's own Blender models, in two poses that VU1 mixes, taken
with their skins from `../dreamcast/assets`, as the recorded instruments are. All the rest is made by the
scripts in `gen/`. No video. Made with Claude.

Tried only in an emulator, PCSX2, never on a real console. There no picture comes late (`python
pace.py`), and in the one picture in eight that was measured the main processor takes at most 15.3 ms of the
16.7 there are. PCSX2 does not count
the time VU1 and the GS take, nor all the waits for memory. VU1's, reckoned by the length of its loops,
comes to 16.6 ms at most; the GS's is not known. A real console might be slower.

## Building

    python build.py              # build/demo.elf; "code" keeps the scene and the song as they are
    python shoot.py b2.5 b9      # looks at some pictures, here at bars 2.5 and 9 of 11
    python pace.py               # what the pictures cost, and how many come late
    python film.py               # records build/film.mkv
    blender -b --factory-startup -P gen/cut.py -- 1232      # build/demo.mp4

It needs ps2dev 2.0.0 in `../tools/ps2/ps2dev`, run through WSL; PCSX2 2.9 in `../tools/ps2/pcsx2`, with a
free BIOS, OpenPS2BIOS 0.8, PINE on port 28011, the host's files allowed, and F9 to record; Python with numpy and
Pillow; Blender for the film.

Built with [ps2dev](https://github.com/ps2dev/ps2dev), whose PS2SDK is under the Academic Free License
2.0. The captions are set in Outfit, under the SIL Open Font License
(`../dreamcast/assets/OFL-outfit.txt`).

## Where things are

- `gen/storm.py`: what happens; `gen/data.py`: how it becomes rows, one for each picture.
- `gen/pack.py`: solids cut in handfuls as VU1 wants them, and pictures of 256 colours.
- `assets/song.txt`: the song; `gen/song2.py` squeezes the instruments for the SPU2.
- `pcsx2.py`: how the emulator is started and spoken to.

## Before changing it

- The kit's `graph_wait_vsync` wipes the GS's sign that it has finished: `rest` waits instead.
- A handful of corners must fit in half of VU1's memory with what it becomes: `most` in `gen/micro.py`, `MOST` in `gen/pack.py`.
- The bubbles bend a small copy of the picture, kept where the glow is made later: it is taken once, after the sea.
