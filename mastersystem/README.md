# Master System: Six Scenes, One Song, One Axolotl

A demo for the Sega Master System (1986): Z80 at 3.58 MHz, 8 KB of memory,
32 colours at once out of 64. Six scenes and one song, 2:48, then it begins
again. It is an ordinary cartridge of 512 KB and needs nothing else.

| Bars | Scene | Pictures a second | Worked out while it runs | Prepared, in the cartridge |
|---|---|---|---|---|
| 0 | The sea at sunset | 50-58 | every line slides on its own and takes its colours | the picture, 20 tables of sky |
| 16 | The name in chrome | 60 | the bend, the bars of light, the text, the stars | the letters, the tables of waves |
| 28 | A road at night | 60, cars and palms 30 | bends, hills, stripes, everything beside the road | the straight road, 64 bends |
| 44 | Waves of colour | 60 | two waves a line, 15 colours on a wheel | a quarter of the picture |
| 52 | The face that turns | 30 | 64x36 dots looked up one by one | a picture of 32x32 |
| 60 | The axolotl in 3D | 20 | the bubbles around it | 75 pictures of it, flat faces and all |
| 72 | The end | about 32 | 36 points turned in space, the bands of light | four shapes |

The song plays on the three square waves and the noise that every console has.
The Japanese console also holds an FM chip (YM2413): there the demo adds a deep
bass, a chord, the lead again and drums. The film was recorded with both.

There is no video and no recorded sound. Code, pictures and music were made with
Claude. No line of Sega's is included; the words `TMR SEGA` in the header are
what an export console looks for before it starts any cartridge.

## Building

    sh build.sh                # code only
    DATA=1 sh build.sh         # reads assets/ again: pictures and song
    ART=1 sh build.sh          # paints assets/ again too

`assets/` holds the pictures (16 colours each) and the song (`song.txt`, notes
as text); `art/` painted them once, `gen/` turns them into the console's data.
Change a file in `assets/` and build with `DATA=1`: no code is touched.

It needs SDCC 4.6.0 and Python with numpy and Pillow, like `../colecovision`.
`build/demo.sms` is the cartridge.

## Before changing it

- The music is played by the interrupt at the bottom of the picture, so no scene
  can slow it.
- A scene's `hook` runs in that same interrupt, before the music: whatever must
  reach the video chip between two pictures goes there.
- In the scenes with work at every line, the lines take all the time of the
  picture: the main program has only the 70 lines below it, about 9,000 T.
- An interrupt that writes to the video chip moves its address. The main program
  writes only with interrupts off, or in scenes whose hook is empty.
- `put` and the loops like it leave 26 T or more between two bytes: the chip
  takes no faster while it draws. Faster loops run only in the blank.
- The vertical scroll cannot change in the middle of a picture; the hills of the
  road are the whole picture going up and down.
- The turning scene puts data where half the code lives: what runs then must
  stay under 0x4000, and `pack.py` refuses a build where it does not.
- `from_bar` in the cartridge is a byte the tests change, to begin at a scene.

## State

Run in Gearsystem 3.9.28 only, as a Japanese console. **Never tried on a real one.**
