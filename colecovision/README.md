# ColecoVision: Six Scenes, One Song, One Axolotl

A demo for the ColecoVision (1982): Z80 at 3.58 MHz, a video chip that allows
two colours every eight pixels, three square waves and a noise. Six scenes and
one song, a little under three minutes, then it begins again.

It is a MegaCart of 128 KB. The first two scenes run in the console's own
1 KB of RAM; the other four need Opcode's **Super Game Module** (24 KB more, and
its three extra voices). Without the module the demo says so and starts over.

| Bars | Scene | Worked out while it runs | Prepared beforehand, in the cartridge |
|---|---|---|---|
| 0 | Tunnel of light, 60 fps (40 with the words) | the turning, the opening circle, the burst, the bubbles | 16 maps of the tunnel, its tiles |
| 12 | The ball of checks, 20 | its path, the running floor, the stars | 16 pictures of the ball turning |
| 24 | The sea bed, 17 | the whole landscape, 32 columns by 12 depths | the map of heights, the perspective table |
| 36 | Three solids, 8 to 15 | turning, light, every filled face | corners, faces, a table for multiplying |
| 48 | A city in the rain, 16 | the reflection in the water, signs, windows, rain, lightning | the picture of the city |
| 60 | The end, 19 | the waves of light, the name, the drops | tiles, letters |

There is no video and no recorded sound in the cartridge. Code, pictures and
music were made with Claude. No line of Coleco's is included.

## Building

    ART=1 sh build.sh          # everything, pictures and song too
    sh build.sh                # code only
    FROM=36 sh build.sh        # begins at a bar, to look at one scene
    DEF=-DBARE sh build.sh     # as if the module were not there

It needs SDCC 4.6.0 in `C:\Program Files\SDCC` and Python with numpy and
Pillow. **SDCC's Windows installer replaced the user's PATH** on 2026-12-27 (it
was put back from a copy): save it first, or unpack the installer with 7-Zip.

`build/demo.col` is the cartridge; `build/bios.rom` is ours, a few instructions
that start it, so that an emulator needs no Coleco file.

## Before changing it

- `clock` counts television frames by looking at the video chip's status, with
  no interrupt. A scene calls `poll()` at least once a frame or the music slows.
- The status is never read between the two bytes of an address: it would undo
  the first.
- While the picture is drawn the chip takes a byte every 28.6 T at best. Loops
  that write then take 29 or more; faster ones run only in the vertical blank.
  An emulator may not show the mistake, a console would.
- The last 64 bytes of a MegaCart bank switch banks when read: `pack.py`
  refuses data there.
- `more_ram()` moves the console's kilobyte, stack included, to the module.
- Lightning is one flash that fades. Nothing here may strobe.

## State

Run in Gearcoleco 1.8.3 only. **Never tried on a real console**, nor with a
real module.

`scene1/` is the first trial, the tunnel alone in a plain 32 KB cartridge.
