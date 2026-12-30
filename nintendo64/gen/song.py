"""assets/song.txt and the recorded instruments, made ready for the mixer: which sound, how fast, how loud, when."""
import numpy as np, struct, wave
STEP, BARS, RATE = 7, 80, 22050         # a step is seven television pictures, a bar sixteen steps
NAMES = 'C C# D D# E F F# G G# A A# B'.split(); NOTE = {n: i for i, n in enumerate(NAMES)}; NOTE.update(Db=1, Eb=3, Gb=6, Ab=8, Bb=10)
# part: how many voices, instrument, loudness, side (-1 to 1), then in television pictures: rises, sinks to, in, ends
PARTS = dict(pad=(4, 'strings', .20, 0, (16, .8, 60, 26)), harp=(4, 'harp', .30, .3, (0, .15, 70, 20)), lead=(2, 'flute', .34, -.12, (3, .75, 40, 12)), synth=(2, 'lead', .15, .2, (1, .7, 30, 10)), horn=(3, 'brass', .22, -.3, (3, .7, 40, 10)), bass=(1, 'bass', .52, 0, (0, .55, 50, 5)), choir=(3, 'choir', .26, 0, (18, .9, 60, 30)), bell=(2, 'bell', .24, -.45, (0, .1, 90, 30)), beat=(3, None, .46, 0, None), tick=(2, None, .22, .25, None), boom=(2, None, .4, 0, None))
DRUM = dict(k=('kick', 1), s=('snare', .8), h=('hat', .6), o=('open', .7), d=('drum', 1), x=('crash', .7), w=('sweep', .7)); GAIN = .42; sides = lambda v, side: (GAIN*v*min(1, 1-side), GAIN*v*min(1, 1+side))
def sounds():
    o, at = bytearray(), {}
    for l in open('assets/sounds/list.txt'):
        n, long, loop, note = l.split(); w = wave.open(f'assets/sounds/{n}.wav'); a = np.frombuffer(w.readframes(1 << 30), '<i2').astype(float); a *= 32000/abs(a).max(); loop = int(loop)
        while len(o) % 16: o.append(0)
        at[n] = (len(at), len(o), len(a), loop, float(note)); o += a.astype('>i2').tobytes()+(a[len(a)-loop:][:64] if loop else np.zeros(64)).astype('>i2').tobytes()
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
def build():
    pcm, at = sounds(); base, v0, turn, ev, starts = {}, 0, {}, [], set(); L = lines()
    for g in dict.fromkeys(p.rstrip('0123456789') for p, *_ in L): base[g] = v0; v0 += PARTS[g][0]
    assert v0 <= 28, v0; field = lambda q: round(533.33*q/16)
    for p, bar, k, x, n16 in L:
        g = p.rstrip('0123456789'); many, ins, loud, side, env = PARTS[g]; t = (bar*16+k)*STEP; v = base[g]+turn.get(g, 0) % many; turn[g] = turn.get(g, 0)+1; f = RATE
        if ins is None: ins, q = DRUM[x]; loud *= q
        else: f = RATE*2**((12*(int(x[-1])+1)+NOTE[x[:-1]]-at[ins][4])/12)
        if g in ('pad', 'choir'): side = (-.55, .55, -.2, .25)[v-base[g]]
        starts.add((t, v)); up, sus, down, end = env or (0, 1, 0, 0); long = n16*STEP; ev.append((t, 0, v, at[ins][0], f, sides(loud, side), field(up)))
        if env:
            if up+1 < long: ev.append((t+up+1, 1, v, 255, 0, sides(loud*sus, side), field(down)))
            ev.append((t+long-1, 2, v, 255, 0, (0, 0), field(end)))
    n = b''.join(struct.pack('>H2BfBBH', t, v, i, f, *(int(np.clip(q*255, 0, 255)) for q in lr), max(1, d)) for t, k, v, i, f, lr, d in sorted(ev) if not (k == 2 and (t+1, v) in starts and False))
    return b''.join(struct.pack('>3If', a, n, l, RATE) for _, a, n, l, _ in at.values()), pcm, n, L
