"""assets/ into build/data.bin and build/data.h."""
import sys; sys.path.insert(0, 'gen')
from blob import *
import song, surf, name, whirl, solid, bubbles
BARS = [12, 12, 14, 14, 14, 14]; BAR = 16*song.STEP; L = [b*BAR for b in BARS]
put('SINE', bytes(int(round(math.sin(i*math.pi/128)*127)) & 255 for i in range(256))); put('LENGTHS', be(*L)); H.update(NAME_LEN=L[0], WAVE_LEN=L[1], WHIRL_LEN=L[2], SOLID_LEN=L[3], BUBBLES_LEN=L[4], END_LEN=L[5])
fr = song.stream(song.frames()); assert len(fr) == sum(L), (len(fr), sum(L)); put('SONG', b''.join(fr)); put('SONGAT', b''.join(sum(len(q) for q in fr[:sum(L[:k])]).to_bytes(4, 'big') for k in range(6)))
name.make(L[0]); surf.chase(L[1]); surf.farewell(L[5]); surf.close(); whirl.make(L[2]); solid.make(L[3]); bubbles.make(L[4])
open('build/data.bin', 'wb').write(blob); open('build/data.h', 'w').write(''.join(f'#define {k} 0x{v:x}\n' for k, v in H.items())); print(sum(L), 'frames', len(blob)//1024, 'KB')
