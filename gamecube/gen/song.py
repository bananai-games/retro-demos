"""The song for src/song.c: the recorded instruments of the Dreamcast's demo and the notes of assets/song.txt: build/song.bin."""
import os, sys, struct, importlib.util; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); sys.path.insert(0, 'gen')
from song_kit import song
def build(bars):
    song.BARS, song.GAIN = bars, 1.; here = os.getcwd(); os.chdir('../dreamcast'); keep = song.sounds(); os.chdir(here); song.sounds = lambda: keep; _, ev, n = song.build(); o = bytearray(16); S = b''; data = b''; at = 16+12*len(keep)+16*n; at += -at % 32
    for _, b, many, loop, _ in keep: a = memoryview(b).cast('h'); S += struct.pack('>2Ii', at+len(data), many, many-loop if loop >= 0 else 0); data += struct.pack(f'>{len(a)}h', *a); data += bytes(-len(data) % 4)
    N = b''.join(struct.pack('>I6BHI', *q[:-1], round(q[-1]*65536/32028) if q[1] == 0 else 0) for q in struct.iter_unpack('<I6BHI', ev)); o[:] = struct.pack('>4I', len(keep), 16, n, 16+len(S)); o += S+N; o += bytes(at-len(o)); open('build/song.bin', 'wb').write(o+data); print('song:', n, 'notes,', len(o+data) >> 10, 'KB')
if __name__ == '__main__': build(82)
