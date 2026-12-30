# PlayStation 2: Axo Neon

A demo for the PlayStation 2 (2000). Six scenes and one song, two minutes and thirty-three seconds, one
night from a storm to the morning.

1. The storm of bubbles: a raft on real waves, the kraken, and three thousand bubbles that carry everybody up.
2. The sea of clouds: by moonlight, through a shoal of silver, until the bubbles burst.
3. The volcano: from rock to rock over a river of lava, with the giant crab behind.
4. The crystal cave: the anglerfish's lantern is the only light, the floor is a mirror, and a moray lives there.
5. The army on the beach: three hundred enemies against four friends, the kraken behind them, and a battle of bubbles.
6. The morning: a meadow above the sea, wind in the grass, and everybody dances.

60 new pictures a second, 640 by 480, one line after the other (480p). Everything is real 3D, drawn
while it runs.

| Who | What |
|---|---|
| Emotion Engine, `src/main.c` | reads the director's row for each picture, bends the kraken's eight arms, moves bubbles, rain, sparks and petals, and writes a list that the DMA follows by itself |
| VU0 | water, clouds and lava: up to seven waves turn every corner in a circle, four corners at a time |
| VU1, `gen/micro.py` | places, mixes and lights every corner of figures, fish and grass, and hands the triangles to the GS; eight small programs, one of them for a lantern that lights the cave corner by corner |
| Graphics Synthesizer | paints: foam and glitter, gloss on wet skins, bubbles, crystals and hot air that bend what is behind them, glow round what shines |
| I/O processor and SPU2, `iop/song.c` | play the song by themselves, with the chip's own echo |
| The disc | gives the director's rows, 64 MB, while the demo plays; a few seconds of them wait in memory |

The raft floats on the same waves that are drawn: `gen/scene1.py` reckons them with the same numbers. The
mirror in the cave is the cave itself, drawn again upside down. A blade of grass is one triangle, in two
poses that VU1 mixes as the wind goes by. The pictures do not all fit in the GS's 4 MB, so they are
sent again whenever they are needed, in the middle of drawing. The figures are Axo Neon's own Blender models:
the four axolotls, its nine enemies and its four giants, taken with their skins from `../dreamcast/assets`,
as the recorded instruments are; the soldiers who are far away are the same models with fewer corners, made
by `gen/world.py`. All the rest is made by the scripts in `gen/`. No video. Made with Claude.

Tried only in an emulator, PCSX2, never on a real console. There, left to run by itself, all 9184
pictures come in time. In the one picture in sixteen that was measured (`python pace.py`) the main
processor takes at most 16.1 ms of the 16.7 there are. PCSX2 does not count the time VU1 and the GS
take, nor all the waits for memory. VU1's, reckoned by the length of its loops, comes to 16.6 ms at
most; the GS's is not known. A real console would probably be slower in places.

## Building

    python build.py              # build/demo.iso, the disc; "code" keeps the scenes as they are, "2 5" makes only those
    python shoot.py b2.5 b60     # looks at some pictures, here at bars 2.5 and 60 of 82
    python pace.py               # what the pictures cost, by scene; "run" plays the demo and counts who comes late
    python film.py               # records build/film.mkv
    blender -b --factory-startup -P gen/cut.py -- 9184      # build/demo.mp4

It needs ps2dev 2.0.0 in `../tools/ps2/ps2dev`, run through WSL; PCSX2 2.9 in `../tools/ps2/pcsx2`, with a
free BIOS, OpenPS2BIOS 0.8, PINE on port 28011, the host's files allowed, and F9 to record; Python with numpy and
Pillow; Blender for the film.

## Where things are

- `gen/scene1.py` to `gen/scene6.py`: what happens; `gen/world.py`: the cast, how it moves, the pictures.
- `gen/data.py`: solids, pictures and rows as `src/main.c` reads them; `gen/pack.py`: solids cut in handfuls for VU1.
- `gen/disc.py`: the disc; `gen/song2.py` and `assets/song.txt`: the song, 82 bars.

## Before changing it

- The kit's `graph_wait_vsync` wipes the GS's sign that it has finished: `rest` waits instead.
- A handful of corners must fit in half of VU1's memory with what it becomes: `most` in `gen/micro.py`, `MOST` in `gen/pack.py`.
- The bubbles bend a small copy of the picture, kept where the glow is made later: it is taken once, after the sea.
- A row may not cross from one lot of the disc to the next: `gen/data.py` leaves the rest of the lot empty.
- What has no picture is painted at half its light: `bright` in `gen/world.py` makes up for it.
- The emulator must not be started twice at once: there is one port to speak to it.

Built with [ps2dev](https://github.com/ps2dev/ps2dev), whose PS2SDK is under the Academic Free License
2.0. The captions are set in Outfit, under the SIL Open Font License
(`../dreamcast/assets/OFL-outfit.txt`).
