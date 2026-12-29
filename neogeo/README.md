# Neo Geo: Axo Neon, a trial scene

One scene for SNK's Neo Geo (1990): 68000 at 12 MHz, 64 KB of memory, 4096 colours at
once, and no background at all: whatever is seen is made of strips sixteen dots wide,
380 of them at most, 96 on a line. 1344 pictures, 22.6 seconds, then it begins again.

| Bars | What | Worked out while it runs | Prepared, in the cartridge |
|---|---|---|---|
| 0 | The dive into the city | every strip's place and size, the colour behind, changed every two lines | where each figure is, the pictures |
| 4 | The chase | the same: towers and giant shrink strip by strip; the street moves by turning fifteen colours | the street's picture |
| 8 | The jaws | the same | |
| 9 | The name | the same: a letter turns by losing width | |

`gen/scene.py` directs: for each picture a list of figures, new colours and words. The
program (2 KB) reads the list, places up to 165 strips and sends them while the
television is dark. The figures are Axo Neon's own Blender models; each tile of 16x16
picks one of 183 palettes. The song is played by the Z80 on the YM2610: FM, square
waves and samples (drums, guitar, choir), all computed by `art/sounds.py`. No video,
nothing recorded from anywhere. Code, pictures and music were made with Claude.

## Building

    python build.py              # build/demo.neo, and build/aes.zip for the emulator
    ART=1 python build.py        # finishes the pictures again, from build/raw/
    SOUND=1 python build.py      # computes the sounds again
    python shoot.py 100 700      # looks at some pictures
    python check.py              # late or odd pictures, the sound's level, the notes
    python film.py               # build/scene.mp4

`art/render.py` runs in Blender 5.3 and needs `../../axo-neon` for the characters; the
finished pictures are in `assets/`. The rest needs SGDK 2.11 in `../tools/sgdk` (its
68000 compiler only), SDCC 4.6, Geolith's libretro core in `../tools/geolith`, Python
with numpy and Pillow.

No line of SNK's is included. The emulator asks for a console program: `src/bios.s` is
ours and only starts the cartridge; `bios/zoom.py` computes the table of shrunk lines.

## Before changing it

- A figure is at most 15 tiles tall: below what is left of a shrunk strip the console
  repeats its last line, and the sixteenth tile, empty, hides that. The giant is two
  halves; `shown()` says where the second begins.
- Strips can only shrink: draw a figure at its largest size.
- Past 96 strips on a line the last ones, those in front, go missing. `build.py` prints
  the worst line; the chase drops its farthest towers by itself.
- Later strips are in front, and a scene lays its drawings out once: what must pass
  behind something needs a strip of its own there.
- About 1000 colours fit in one darkness beside the strips: fades take three pictures.
- In SDCC's assembler an absolute area must not be called `_CODE`: it crashes.

## State

Run in Geolith only, with a console program of our own. **Never tried on a real console,
nor with SNK's program**, which also looks in the cartridge for a passage that is not here.
