# Neo Geo: Axo Neon

A demo for SNK's Neo Geo (1990): 68000 at 12 MHz, 64 KB of memory, 4096 colours at once,
and no background at all: whatever is seen is made of strips sixteen dots wide, 380 of them
at most, 96 on a line. Six scenes, one song, 9184 pictures, 2:34, then it begins again.

| Bars | What | Worked out while it runs | Prepared, in the cartridge |
|---|---|---|---|
| 0 | The dive: the open sea, then down along the city | every strip's place and size, the colour behind, changed every two lines | where each figure is, the pictures |
| 12 | The street: the traffic, the chase, the jaws | the same: whatever is far shrinks strip by strip; the road moves by turning fifteen colours | the road's picture |
| 26 | The throat: eight rings of nine balls | the same | the light on each ring |
| 38 | The fight | the same: arena and fighters shrink together | the blows, picture by picture |
| 54 | The bubbles | 240 points in 3D: turned, put in order of depth and drawn, 30 times a second; from one shape to the next | the eight shapes, the angles |
| 68 | The parade, the name | as in the first | |

`gen/scene.py` directs, with the tools in `gen/stage.py`: for each picture a list of figures,
new colours and words. The program (10 KB) reads the list, places up to 274 strips and sends
them while the television is dark. The figures are Axo Neon's own: Blender models, and its
drawings for the animals, the crab and the things. Each tile of 16x16 picks one of its set's
palettes. The song is played by the Z80 on the YM2610: FM, square waves and samples (drums,
guitar, choir), all computed by `art/sounds.py`. No video, nothing recorded from anywhere.
Code, pictures and music were made with Claude.

The cartridge is 6.5 MB: 3 MB of lists, 0.6 MB of tiles, 1 MB of samples, 132 KB of song.

## Building

    python build.py              # build/demo.neo, and build/aes.zip for the emulator
    ART=1 python build.py        # finishes the pictures again, from build/raw/
    SOUND=1 python build.py      # computes the sounds again
    python shoot.py 100 700      # looks at some pictures
    python check.py              # late or odd pictures, the sound's level, the notes
    python film.py               # build/demo.mp4

`art/render.py` runs in Blender 5.3; it and `art/cast.py` need `../../axo-neon` for the
characters; the finished pictures are in `assets/`. The rest needs SGDK 2.11 in
`../tools/sgdk` (its 68000 compiler only), SDCC 4.6, Geolith's libretro core in
`../tools/geolith`, Python with numpy and Pillow.

No line of SNK's is included. The emulator asks for a console program: `src/bios.s` is
ours and only starts the cartridge; `bios/zoom.py` computes the table of shrunk lines.

## Before changing it

- A figure is at most 15 tiles tall: below what is left of a shrunk strip the console
  repeats its last line, and the sixteenth tile, empty, hides that. The giant is two
  halves; `shown()` says where the second begins.
- Strips can only shrink: draw a figure at its largest size.
- Past 96 strips on a line the last ones, those in front, go missing. `build.py` prints
  the worst line; `thin()` drops the farthest towers or balls.
- Later strips are in front, and a scene lays its drawings out once: what must pass
  behind something needs a strip of its own there. On the road what comes later is
  farther, so it takes earlier strips.
- About 1000 colours fit in one darkness beside the strips: `Set.fade()` splits them.
- The letters after a set's pictures in `tiles.SETS` are the scenes that use it. Sets that
  never meet share palette numbers; a scene's colours are all handed over as it begins.
- While a scene's drawings are being laid its first pictures may be left out: no words
  nor lasting colours in the first five.
- The pictures' lists are in megabytes that take turns at 0x200000. The number in the
  `.neo` head must not be a real game's: the emulator then imitates that game's board.
- In SDCC's assembler an absolute area must not be called `_CODE`: it crashes.

## State

Run in Geolith only, with a console program of our own: no late pictures. **Never tried on a
real console, nor with SNK's program**, which also looks in the cartridge for a passage that is
not here.
