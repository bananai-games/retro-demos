"""The song for src/song.c: the recorded instruments of the Dreamcast's demo and the notes of assets/song.txt, for a chip that
plays 48000 numbers a second."""
import os, struct, importlib.util
_ = importlib.util.spec_from_file_location('dreamcast_song', '../dreamcast/gen/song.py'); song = importlib.util.module_from_spec(_); _.loader.exec_module(song)
song.PARTS.update(pluck=(4, 'harp', .26, -.25, (0, .05, 16, 8)))
def build(bars):
    song.BARS, song.GAIN = bars, 1.; here = os.getcwd(); os.chdir('../dreamcast'); keep = song.sounds(); os.chdir(here); song.sounds = lambda: keep; _, ev, n = song.build(); S = data = b''; at = 16+12*len(keep)+16*n; at += -at % 32
    for _, b, many, loop, _ in keep: S += struct.pack('<2Ii', at+len(data), many, min(many-1, many-loop) if loop >= 0 else 0); data += b+bytes(-len(b) % 4)
    N = b''.join(struct.pack('<I6BHI', *q[:-1], round(q[-1]*65536/48000) if q[1] == 0 else 0) for q in struct.iter_unpack('<I6BHI', ev)); o = struct.pack('<4I', len(keep), 16, n, 16+len(S))+S+N; return o+bytes(at-len(o))+data
