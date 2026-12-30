# Nintendo 64: Axo Neon

A demo for the Nintendo 64 (1996). Six scenes and one song, two minutes and twenty-nine seconds, one
day from dawn to night.

1. The island in the sky: through a waterfall, and onto a whale that carries an island.
2. The giant wood: down a brook on a leaf, and somebody follows.
3. The river: four friends race on boards, over falls and logs.
4. The castle of glass: on a floor like a mirror a pool of metal learns shapes.
5. The storm: a mountain opens its eyes and stands up.
6. The feast: everybody on the whale's back, with lanterns and fireworks.

30 new pictures a second, 320 by 240, 32-bit colours. Everything is real 3D, turned, lit, hazed and
drawn while it runs: smooth pictures on the solids, exact depth, true transparency, solids that
mirror what is around them, a floor that mirrors the hall.

| Who | What |
|---|---|
| The processor, `src/main.c` | reads the director's row for each picture, places the solids, mixes two poses where one bends or melts, plays the notes |
| RSP | turns and lights up to about 7000 faces a picture (libdragon's magma), mixes the 28 voices |
| RDP | paints them, with haze, transparency and smooth edges |

On the cartridge (14 MB): the solids, their pictures, the recorded instruments, the notes, and the
rows. It wants the Expansion Pak. The figures are Axo Neon's own Blender models; all the
rest is made by the scripts in `gen/`. No video, nothing recorded from anywhere. Made with Claude.

Tried only in an emulator, ares, never on a real console. There, of 4480 pictures seven come late, all
at the feast (`python pace.py`); but ares does not count the time the RDP takes to paint. By our own
reckoning (`check.py`) it paints 2.3 screens a picture, 3 or 4 in the castle, the storm and the feast,
and 5 when the whale comes out of the mist: there a real console might slow down.

## Building

    python gen/assets.py         # build/assets.bin, from assets/ and gen/; with a number, that scene alone
    python build.py              # build/demo.z64
    python shoot.py b1.7 b9      # looks at some pictures, here at bars 1.7 and 9
    python pace.py               # plays it once: late pictures, and what each costs
    python build.py talk         # the same with the kit's messages on, in build/ares.log; then
    python weigh.py 0 8          # what each solid costs the RSP at those bars
    python check.py              # every picture, the sound's level, how much there is to paint
    python film.py               # build/demo.mp4

It needs libdragon's preview branch and its Windows toolchain in `../tools/n64/tc`, `n64tool` built
for Linux in `../tools/n64/host` and run through WSL, ares 148 in `../tools/n64/ares`, Python with
numpy and Pillow, and Blender for the film.

ares has no way to be asked for a picture, so `shoot.py` reads its memory from outside, where the
demo leaves word (`Link` in `src/main.c`), and does itself what the video chip does to the edges.

The captions are set in Outfit, under the SIL Open Font License (`assets/OFL-outfit.txt`).

## Where things are

- `gen/scene1.py` to `gen/scene6.py`: what happens, scene by scene; `gen/stage.py`: how it becomes rows.
- `gen/places.py`, `gen/lands.py`: what scenery is built from; `gen/figures.py`: the axolotls.
- `assets/song.txt`: the song; `gen/song.py` reads it.

## Before changing it

- One picture's name, one load: faces are grouped by the name of their picture. Loading it again
  for every face once cost 40 of the 74 thousandths of a second.
- The kit wants the direction in which light travels, not where the sun is.
- A new voice of the kit's mixer begins at full volume: it is set to nothing first.
- Corners are kept in eighths, in 16 bits: no solid may reach beyond 4095.
- Two solids of one name are one solid: `gen/scenes.py` stops if they differ.
