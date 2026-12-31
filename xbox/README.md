# Xbox: Axo Neon

A demo for the Xbox (2001). Six scenes and one song, two minutes and thirty-three seconds: a night in Axo City, when somebody steals
all its light, and the four who go and bring it home before dawn.

1. The city of neon: four friends under their umbrellas in a wet street that shows all its signs again, until the signs go off one by one.
2. The chase: two motorbikes behind an airship, on the high road and through a tunnel, and the enemies after them on wheels.
3. The clock tower: from wheel to turning wheel, with the king of the crabs below and the moon behind the clock's face.
4. The glass way: a corridor under the sea, and a moray that winds itself round it.
5. The lightning factory: a kraken keeps the light in a ball of glass; four cables to pull out.
6. The dawn: the city goes on again, street after street, and everybody dances on the roof.

60 new pictures a second, 640 by 480. Everything is real 3D, drawn while it runs.

| Who | What |
|---|---|
| The main processor, a Pentium III, `src/main.c` | reads the director's row for each picture and writes the orders for the graphics chip, with no library in between; bends the kraken's arms |
| The same, `src/song.c` | mixes the song's voices, 48000 times a second, with its echo; under water it sounds muffled |
| NV2A, the graphics chip: its programs for corners, `gen/vsh.py` | seventeen of them: place every corner, mix the figures' poses, light with four lamps, find where the street is, make rain and confetti fall |
| NV2A again: its combiners | work out the light of every single point, in up to seven steps |
| The disc, `src/disc.c` | gives the director's rows, 76 MB, while the demo plays; the next scene comes in while this one ends |

- **Light on each point**: how a point looks is kept exact by a cube of directions, so the great light and what shines are worked out for each point and not only at the corners.
- **Carved metal**: in the clock and in the factory a picture says which way each point of the metal looks; curls, rivets and scratches are only there, and the light finds them.
- **Shadows**: first the scene is drawn as the light sees it, 1024 by 1024, and only the distances are kept. In the factory the light is a ball, or a flash of lightning at one side: the shadows jump with it.
- **The wet street**: the world is drawn once more, upside down; the street shows that picture, bent by the rings of the drops, more where there are pools and where one looks at it flat.
- **Glass**: what is behind it is copied, and shown again bent, with a little of the sky in it.
- **Paint**: motorbikes and cars show a city that slides over them. **Light through water**: a moving net of it, only where the sun gets.
- **Glow**: what is bright is copied small, spread, and put back on top.

The figures are Axo Neon's own Blender models: the four axolotls, its nine enemies and its four giants, taken with their skins
from `../dreamcast/assets`, as the recorded instruments and the font (Outfit, SIL OFL) are. All the rest is made by the scripts in
`gen/`. No video. Made with Claude.

It starts from a flash ROM of our own (`src/start.S`): nothing of Microsoft's is in it, or is needed to try it. Tried only in an
emulator, xemu, never on a real console, where it would need another way to start. There, left to run by itself from
beginning to end, 31 of 9116 pictures came late; the main processor's work was heaviest at 10.3 ms of the 16.7 there are. xemu does not count how long the graphics
chip takes, which is not known: the last scene, with up to three hundred and sixty thousand corners a picture in all its passes, could be slower on a real console.

## Building

    python build.py              # build/flash.bin and build/demo.iso; "code" only the first, "2 5" only those scenes, "song" the song
    python shoot.py b2.5 b70     # looks at some pictures, here at bars 2.5 and 70 of 82, in build/shots.png
    python film.py               # build/demo.mp4, read one picture at a time together with its piece of the song
    python film.py run           # leaves the demo alone, from its beginning to its end, and counts the pictures that come late

It needs gcc for 32 bits, run through WSL; xemu 0.8.141 in `../tools/xbox/xemu`, without any file of the console's own; Python with
numpy and Pillow; Blender for the film.

## Where things are

- `gen/act1.py` to `gen/act6.py`: what happens; `gen/props.py`: airship, gears, tubes. The cast and how it moves come from `../playstation2/gen/world.py`.
- `gen/director.py`: a row for each picture; `gen/looks.py`: the pictures; `gen/nv.py`: solids and pictures as the chip reads them; `gen/data.py`: puts everything together.
- `gen/tune.py` and `assets/song.txt`: the song, 82 bars.

## Before changing it

- The chip holds 136 instructions for corners and the programs together have more than twelve hundred: each is loaded when it is needed.
- The second colour keeps its alpha only if the light control says so (0x294, bit 17); otherwise it is always 1.
- An operand that an instruction does not use must still name a register, or xemu stops.
- What a corner does not carry keeps its last value: a figure without a second pose must be given zeros.
- What all scenes share is loaded once (13 MB); a scene's own part has 6 MB, twice, for two are in memory while one gives way to the next. The numbers of the shared solids and pictures are in every scene's rows: when they change, all scenes must be made again.
- A row never crosses from a block of 128 KB into the next; the ring holds ninety-six of them.
- The orders for one picture take up to about 480 KB, of the 1.5 MB there are.
- xemu must use its Vulkan renderer: with the other one the map of the shadows goes back and forth through the memory.
