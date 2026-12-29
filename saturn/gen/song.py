"""assets/song.txt and the recorded instruments, made ready for the sound processor: build/sound.bin, what its memory holds."""
import numpy as np, struct, wave
STEP, BARS, BAR = 7, 78, 112
NAMES = 'C C# D D# E F F# G G# A A# B'.split(); NOTE = {n: i for i, n in enumerate(NAMES)}; NOTE.update(Db=1, Eb=3, Gb=6, Ab=8, Bb=10)
# part: how many voices, instrument, loudness, side (-15 left .. 15 right), echo 0-7, how it rises, sinks to, sinks, ends (the chip's own rates)
PARTS = dict(pad=(4, 'strings', .30, 0, 4, (13, 2, 0, 12)), harp=(4, 'harp', .34, 5, 5, (31, 9, 6, 14)), lead=(2, 'flute', .42, -2, 6, (22, 5, 2, 15)), synth=(2, 'lead', .22, 3, 5, (28, 6, 3, 16)), horn=(3, 'brass', .30, -5, 5, (22, 6, 3, 14)), bass=(1, 'bass', .60, 0, 0, (31, 7, 4, 18)), choir=(3, 'choir', .34, 0, 6, (15, 2, 0, 11)),
    bell=(2, 'bell', .30, -8, 6, (31, 8, 6, 12)), beat=(2, None, .66, 0, 1, (31, 0, 0, 14)), tick=(2, None, .26, 4, 2, (31, 0, 0, 14)), boom=(1, None, .9, 0, 5, (31, 0, 0, 10)))
DRUM = dict(k=('kick', 1), s=('snare', .8), h=('hat', .6), o=('open', .7), d=('drum', 1), x=('crash', .8), w=('sweep', .7))
KEEP = dict(crash=(1, 8, 1.7), sweep=(2, 8, 9), drum=(1, 8, 9), open=(1, 8, .45), kick=(1, 16, .45), snare=(1, 16, .5), harp=(1, 8, 9))          # these are kept shorter: (one dot in how many, bits, seconds)
def sounds():
    o, at = bytearray(), {}
    for l in open('assets/sounds/list.txt'):
        n, long, loop, note = l.split(); w = wave.open(f'assets/sounds/{n}.wav'); a = np.frombuffer(w.readframes(1 << 30), '<i2').astype(float); loop = int(loop); slow, bits, sec = KEEP.get(n, (1, 16, 9)); a = a[:int(sec*22050)]
        if slow > 1: a = np.convolve(a, np.ones(slow)/slow, 'same')[::slow]
        a = a/np.abs(a).max()
        if not loop: f = min(500, len(a)//3); a[-f:] *= np.linspace(1, 0, f); a = np.append(a, np.zeros(4))
        while len(o) % 4: o.append(0)
        at[n] = (len(o), len(a), len(a)-loop if loop else len(a)-3, bits, slow, float(note)); o += np.round(a*(32767 if bits == 16 else 127)).astype('>i2' if bits == 16 else 'i1').tobytes()
    return bytes(o), at
def lines():
    """(part, bar, step, note, how many steps); a part named with a number is a line of its own."""
    G = {}
    for l in open('assets/song.txt'):
        if l[0] == '#' or not l.strip(): continue
        p, bar, *q = l.split(); q = [x for x in q if x != '|']; assert len(q) % 16 == 0, (p, bar, len(q))
        for k in range(len(q)//16): G[p, int(bar)+k] = q[k*16:k*16+16]
    o = []
    for p in dict.fromkeys(a for a, _ in G):
        flat = [x for b in range(BARS) for x in G.get((p, b), ['.']*16)]; k = 0
        while k < len(flat):
            if flat[k] in '-.': k += 1; continue
            e = k+1
            while e < len(flat) and flat[e] == '-': e += 1
            o.append((p, k//16, k % 16, flat[k], e-k)); k = e
    return o
def effect():
    """An echo that goes from side to side, for the effect processor: two distances of three steps in the ring."""
    c = [int(v*4096)*8 & 0xffff for v in (.42, .8, .62, 0)]+[0]*60; far = round(3*STEP/59.826*44100); m = [0, far, 16384, 16384+far]+[0]*28; P = [0]*128
    MRT, MWT, IWT, XSEL, COEF, ZERO, BSEL, EWT = 1 << 29, 1 << 30, 1 << 37, 1 << 47, 1 << 45, 1 << 17, 1 << 16, 1 << 28; use = lambda i, k: i << 38 | XSEL | COEF | k << 9
    P[1] = MRT | 1 << 2; P[3] = IWT | MRT | 3 << 2; P[5] = IWT | 1 << 32
    P[7] = use(1, 0) | ZERO; P[8] = use(0x20, 1) | BSEL; P[9] = MWT | use(0, 2) | ZERO; P[10] = EWT | BSEL | use(0, 3); P[11] = MWT | 2 << 2 | use(1, 2) | ZERO; P[12] = EWT | 1 << 24
    return struct.pack('>64H32H', *c, *m)+b''.join(struct.pack('>Q', v) for v in P)
def build(program):
    S, at = sounds(); IN = 0x10000; names, table, ev, heard = [], bytearray(), [], []; turns, base = {}, {}; v0 = 0
    groups = dict.fromkeys(p.rstrip('0123456789') for p, *_ in lines())
    for g in groups: base[g] = v0; v0 += PARTS[g][0]
    assert v0 <= 32, v0
    def sound(n, g):
        if (n, g) not in names:
            a, long, loop, bits, slow, _ = at[n]; a += IN; ar, d1, dl, rr = PARTS[g][5]; names.append((n, g)); table.extend(struct.pack('>8H', 1 << 5 | (bits == 8) << 4 | a >> 16, a & 0xffff, loop, long-1, 0 << 11 | d1 << 6 | ar, dl << 5 | rr, PARTS[g][4], 0))
        return names.index((n, g))
    for p, bar, k, x, n16 in lines():
        g = p.rstrip('0123456789'); many, ins, loud, side, echo, env = PARTS[g]; t = (bar*16+k)*STEP; v = base[g]+turns.get(g, 0) % many; turns[g] = turns.get(g, 0)+1; f = 1.
        if ins is None: ins, q = DRUM[x]; loud = loud*q; long = 200
        else: f = 2**((12*(int(x[-1])+1)+NOTE[x[:-1]]-at[ins][5])/12); long = n16*STEP
        r = f*.5/at[ins][4]; o = int(np.floor(np.log2(r))); fns = round((r/2.**o-1)*1024); fns = min(1023, fns); s = side if g != 'pad' else (-9, -3, 4, 10)[v-base[g]]; s = s if g != 'choir' else (-10, 0, 10)[v-base[g]]
        ev.append((t, 1, v, sound(ins, g), (o & 15) << 11 | fns, min(255, round(-20*np.log10(loud)/.3765)), -s | 0 if s > 0 else 0x10 | 0, s)); heard.append((t, n16, x, p, v))
        if long < 200: ev.append((t+long-1, 0, v, 0xff, 0, 0, 0, 0))
    ev.sort(); own, o = {}, bytearray(); starts = sorted((t, v) for t, k, v, *_ in ev if k)
    for t, k, v, i, pitch, tl, _, s in ev:
        if not k and any(v == w and t < u <= t+1 for u, w in starts): continue
        side = (0x10 | min(15, s)) if s < 0 and False else (min(15, abs(s)) | (0x10 if s > 0 else 0)); o += struct.pack('>HBBHBB', t, v, i, pitch, tl, side)
    o += b'\xff'*8; m = bytearray(IN); m[0:8] = struct.pack('>II', 0xff0, 0x1000); m[0x1000:0x1000+len(program)] = program; e = effect(); m[0x2000:0x2000+len(e)] = e; m[0x3000:0x3000+len(table)] = table; assert len(program) < 0x1000 and len(o) < IN-0x4000, len(o); m[0x4000:0x4000+len(o)] = o; m += S; assert len(m) <= 0x70000, len(m)
    print('sound', len(m)//1024, 'KB of 448,', v0, 'voices of 32,', len(o)//8, 'changes'); return bytes(m), heard
if __name__ == '__main__': open('build/sound.bin', 'wb').write(build(open('build/ear.bin', 'rb').read())[0])
