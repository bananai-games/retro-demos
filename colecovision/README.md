# ColecoVision: the trial scene

An axolotl in a bubble inside a tunnel of light, about twenty seconds, with its
own tune. A real cartridge of 32 KB for the console of 1982: Z80 at 3.58 MHz,
1 KB of RAM, 16 KB of video memory, 15 colours, two of them every 8 pixels.

    sh build.sh          # build/demo.col (and gen.py first, when the pictures change)
    python -I gen.py     # src/data.h: tiles, maps, axolotl, sprites, letters

- The tunnel is two tables and one addition: a cell of the map is phase and
  direction of the light in one byte, and the step added to all 768 of them
  every frame moves it. The maps (16 positions of the centre) are prepared by
  `gen.py`; there is no video in the cartridge, and the maps are not computed
  on the console: say so if anybody asks.
- 60 frames a second in Gearcoleco 1.8.3, except the second of the burst (54).
- It calls nothing in the console's BIOS. `build/bios.rom` is ours, eight
  instructions that start a cartridge, so that an emulator needs no Coleco file.
- **Never tried on a real console.** The video chip takes a byte every 28.6 T
  while it draws; the tunnel writes one every 32.
- The compiler is SDCC 4.6.0 in `C:\Program Files\SDCC`. **Its installer
  replaced the user's PATH** on 2026-12-27 (it was put back from a copy): save
  it first, or unpack the installer with 7-Zip.
