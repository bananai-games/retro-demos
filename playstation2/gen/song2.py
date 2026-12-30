"""The song for the PS2's second processor: the recorded instruments of the Dreamcast's demo in the SPU2's own squeezed form,
and the notes of assets/song.txt, as iop/song.c reads them: build/song.bin."""
import sys, struct, wave, os, numpy as np; sys.path.insert(0, '../dreamcast/gen'); import song
A = '../dreamcast/assets/sounds/'; F = np.array([(0, 0), (60, 0), (115, -52), (98, -55), (122, -60)])/64.
def squeezed(a, loop):
    """28 samples in 16 bytes: for each lot the way of guessing the next sample, and the step, that err least."""
    a = np.concatenate([a, np.zeros(-len(a) % 28)]); f, sh = (x.ravel() for x in np.meshgrid(np.arange(5), np.arange(13), indexing='ij')); k1, k2 = F[f].T; step = 2.**(12-sh); h1 = h2 = 0.; o = []; n = len(a)//28
    for b in range(n):
        x1, x2 = np.full(65, h1), np.full(65, h2); e = np.zeros(65); Q = []
        for s in a[b*28:b*28+28]: g = x1*k1+x2*k2; q = np.clip(np.round((s-g)/step), -8, 7); y = np.clip(g+q*step, -32768, 32767); e += (y-s)**2; x2, x1 = x1, y; Q.append(q)
        i = int(e.argmin()); h1, h2 = x1[i], x2[i]; q = np.array(Q)[:, i].astype(int) & 15; flag = (4 if loop is not None and b == loop else 0) | ((3 if loop is not None else 1) if b == n-1 else 0) | (2 if loop is not None else 0); o.append(bytes([f[i] << 4 | sh[i], flag])+bytes((q[::2] | q[1::2] << 4).astype('u1')))
    return b''.join(o)
def sounds():
    o = []; sounds.k = {}
    for l in open(A+'list.txt'):
        n, long, loop, note = l.split(); w = wave.open(A+n+'.wav'); a = np.frombuffer(w.readframes(1 << 30), '<i2').astype(float); a *= 29000/abs(a).max(); loop = int(loop); k = 1.
        if len(a) > 66000: a = a[:66000]*np.minimum(1, np.arange(66000)[::-1]/9000)
        if loop:         # the part that goes round must be a whole number of lots, and begin with one
            new = max(1, round(loop/28))*28; k = new/loop; tail = np.concatenate([a, a[-loop:][:64]]); a = np.interp(np.arange(round(len(a)*k))/k, np.arange(len(tail)), tail); a = np.concatenate([np.zeros(-len(a) % 28), a]); at = (len(a)-new)//28
        path = f'build/{n}.adpcm'; b = open(path, 'rb').read() if os.path.exists(path) else squeezed(a, at if loop else None); open(path, 'wb').write(b); sounds.k[n] = k; o.append((n, b+bytes(-len(b) % 64), 0, 0, float(note)))
    return o
def build(bars):
    song.sounds, song.BARS, song.GAIN = sounds, bars, 1.; snd, ev, n = song.build(); K = [sounds.k[q[0]] for q in snd]; ev = bytearray(ev)
    for i in range(0, len(ev), 16):
        if ev[i+4] == 0: f, = struct.unpack_from('<I', ev, i+12); struct.pack_into('<I', ev, i+12, min(0x3fff, round(f*K[ev[i+6]]*4096/48000)))
    data = b''.join(q[1] for q in snd); at, S = 0, b''
    for q in snd: S += struct.pack('<3I', at, len(q[1]), 0); at += len(q[1])
    a = 64; b = a+len(S)+(-len(S) % 16); c = b+len(ev); c += -c % 64; o = bytearray(c); o[:32] = struct.pack('<8I', 0, 0, len(snd), a, n, b, c, len(data)); o[a:a+len(S)] = S; o[b:b+len(ev)] = ev; o += data; o += bytes(-len(o) % 128); open('build/song.bin', 'wb').write(o); print('song:', n, 'notes,', len(data)//1024, 'KB of sounds,', len(o)//1024, 'KB in all'); assert len(o) < 1500000
if __name__ == '__main__': build(12)
