"""assets/song.txt and the recorded instruments, made ready for the sound chip: which sound, how fast, how loud, when."""
import numpy as np, struct, wave
STEP, BARS, RATE = 7, 11, 22050         # a step is seven television pictures, a bar sixteen steps
NAMES = 'C C# D D# E F F# G G# A A# B'.split(); NOTE = {n: i for i, n in enumerate(NAMES)}; NOTE.update(Db=1, Eb=3, Gb=6, Ab=8, Bb=10)
# part: how many voices, instrument, loudness, side (-1 to 1), then in television pictures: rises, sinks to, in, ends
PARTS = dict(pad=(4, 'strings', .20, 0, (16, .8, 60, 26)), harp=(4, 'harp', .30, .3, (0, .15, 70, 20)), lead=(2, 'flute', .34, -.12, (3, .75, 40, 12)), synth=(2, 'lead', .15, .2, (1, .7, 30, 10)), horn=(3, 'brass', .22, -.3, (3, .7, 40, 10)), bass=(1, 'bass', .52, 0, (0, .55, 50, 5)), choir=(3, 'choir', .26, 0, (18, .9, 60, 30)), bell=(2, 'bell', .24, -.45, (0, .1, 90, 30)), beat=(3, None, .46, 0, None), tick=(2, None, .22, .25, None), boom=(2, None, .4, 0, None))
DRUM = dict(k=('kick', 1), s=('snare', .8), h=('hat', .6), o=('open', .7), d=('drum', 1), x=('crash', .7), w=('sweep', .7)); GAIN = .62
def sounds():
    o = []
    for l in open('assets/sounds/list.txt'):
        n, long, loop, note = l.split(); w = wave.open(f'assets/sounds/{n}.wav'); a = np.frombuffer(w.readframes(1 << 30), '<i2').astype(float); a *= 32000/abs(a).max()
        if len(a) > 65000: a = a[:65000]*np.minimum(1, np.arange(65000)[::-1]/9000)        # as many as a voice can count
        o.append((n, a.astype('<i2').tobytes(), len(a), len(a)-int(loop) if int(loop) else -1, float(note)))
    return o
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
    snd = sounds(); at = {q[0]: (i, q[4]) for i, q in enumerate(snd)}; base, v0, turn, ev = {}, 0, {}, []; L = lines()
    for g in dict.fromkeys(p.rstrip('0123456789') for p, *_ in L): base[g] = v0; v0 += PARTS[g][0]
    assert v0 <= 64, v0; loud_ = lambda v: int(np.clip(v*GAIN*255, 0, 255))
    for p, bar, k, x, n16 in L:
        g = p.rstrip('0123456789'); many, ins, loud, side, env = PARTS[g]; t = (bar*16+k)*STEP; v = base[g]+turn.get(g, 0) % many; turn[g] = turn.get(g, 0)+1; f = RATE
        if ins is None: ins, q = DRUM[x]; loud *= q
        else: f = RATE*2**((12*(int(x[-1])+1)+NOTE[x[:-1]]-at[ins][1])/12)
        if g in ('pad', 'choir'): side = (-.55, .55, -.2, .25)[v-base[g]]
        up, sus, down, end = env or (0, 1, 0, 0); long = n16*STEP; ev.append((t, 0, v, at[ins][0], round(f), loud_(loud), side, up))
        if env:
            if up+1 < long: ev.append((t+up+1, 1, v, 0, 0, loud_(loud*sus), side, down))
            ev.append((t+long-1, 2, v, 0, 0, 0, side, end))
    return snd, b''.join(struct.pack('<I6BHI', t, k, v, i, vol, round(127.5+127.5*side), 0, max(1, d), f) for t, k, v, i, f, vol, side, d in sorted(ev)), len(ev)
