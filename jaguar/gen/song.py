"""assets/song.txt and the recorded instruments, made ready for the sound processor: the dots in
pairs, each with the one after it, and for every picture what changes in the eleven voices."""
import numpy as np, struct, wave
RATE = 26590906/(64*23); STEP, BARS = 7, 78
# part: voices, instrument, loudness, side (-1..1), echo, how it fades: (attack, down to, over, after)
PARTS = dict(str1=((0,), 'strings', .30, -.6, .35, (24, .85, 60, 20)), str2=((1,), 'strings', .30, .6, .35, (24, .85, 60, 20)), str3=((2,), 'strings', .28, 0, .35, (24, .85, 60, 20)), harp=((3, 4), 'harp', .40, .35, .5, (0, .12, 40, 12)),
    lead=((5,), 'flute', .50, -.1, .55, (3, .75, 40, 8)), bass=((6,), 'bass', .72, 0, .05, (0, .5, 50, 4)), choir=((7,), 'choir', .42, 0, .6, (16, .9, 60, 24)), horn=((7,), 'brass', .36, -.25, .4, (2, .7, 30, 6)), synth=((5,), 'lead', .30, .15, .5, (1, .7, 30, 6)),
    bell=((8,), 'bell', .36, -.4, .7, (0, .1, 80, 20)), beat=((9,), None, .8, 0, .1, None), tick=((10,), None, .34, .2, .15, None))
DRUM = dict(k=('kick', 1), s=('snare', .72), h=('hat', .55), o=('open', .6), d=('drum', 1.15), x=('crash', 1.1), w=('sweep', 1.2), c=('clap', .8))
NOTE = {n: i for i, n in enumerate('C C# D Eb E F F# G Ab A Bb B'.split())}
def sounds():
    """Halved in rate, eight bits deep, as loud as they fit."""
    o, at = bytearray(), {}
    for l in open('assets/sounds/list.txt'):
        n, long, loop, note = l.split(); w = wave.open(f'assets/sounds/{n}.wav'); a = np.frombuffer(w.readframes(1 << 30), '<i2').astype(float); loop = int(loop)//2; a = a[:len(a)//2*2].reshape(-1, 2).mean(1); a = np.round(a/np.abs(a).max()*127)
        if not loop: f = min(200, len(a)); a[-f:] = np.round(a[-f:]*np.linspace(1, 0, f)); a = np.append(a, [0, 0, 0]); loop = 1
        b = np.append(a, a[len(a)-loop]).astype(int) & 255; p = (b[:-1] << 8 | b[1:]).astype('>u2').tobytes()
        while len(o) % 8: o.append(0)
        at[n] = (len(o), len(o)+len(p), loop*2, float(note)); o += p
    return bytes(o), at
NOTE['A#'] = 10; NAMES = 'C C# D D# E F F# G G# A A# B'.split(); NOTE.update({'D#': 3, 'G#': 8})
def lines():
    """(part, bar, step, note, how many steps), the bars played again included."""
    G = {}
    for l in open('assets/song.txt'):
        if l[0] == '#' or not l.strip(): continue
        p, bar, *q = l.split()
        if p == '=':
            n, to, *q = q; up = int(q[0]) if q else 0; only = q[1:]
            for (a, b), v in list(G.items()):
                if int(bar) <= b < int(bar)+int(n) and (not only or a in only): G[a, b-int(bar)+int(to)] = [x if x in '-.' or a in ('beat', 'tick') else NAMES[(NOTE[x[:-1]]+up) % 12]+str(int(x[-1])+(NOTE[x[:-1]]+up)//12) for x in v]
            continue
        q = [x for x in q if x != '|']; assert len(q) % 16 == 0, (p, bar, len(q))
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
def play(base, at):
    """The changes, picture by picture: how many, then eight bytes each: kind and voice, instrument, loudness, side, step."""
    names = list(at); N = STEP*16*BARS; ev = [[] for _ in range(N+80)]; heard = []
    turns = {}
    for p, bar, k, x, n16 in lines():
            vs, ins, loud, side, echo, env = PARTS[p]; loud *= .66
            t = (bar*16+k)*STEP; long = n16*STEP; v = vs[turns.get(p, 0) % len(vs)]; turns[p] = turns.get(p, 0)+1; n = ins; amp = loud; f = 1
            if n is None: n, g = DRUM[x]; amp *= g; env2 = (0, 1, 1, 1); long = int((at[n][1]-at[n][0])/2/22050*60)+2
            else: env2 = env; f = 2**((12*(int(x[-1])+1)+NOTE[x[:-1]]-at[n][3])/12)
            heard.append((t, n, x, v)); step = round(22050/RATE*f*65536); pan = round((side+1)*7.5); a, sus, over, rel = env2; ec = round(echo*15); V = lambda j: amp*(min(1, (j+1)/(a+1)))*(sus+(1-sus)*np.exp(-max(0, j-a)/over*2.5))
            ev[t].append((1, v, names.index(n), V(0), pan << 4 | ec, step)); last = V(0)
            for j in range(1, long+rel):
                if t+j >= len(ev): break
                z = V(j) if j < long else V(long)*max(0, 1-(j-long+1)/rel)
                if abs(z-last) > .006 or (z == 0 and last): ev[t+j].append((2, v, 0, z, 0, t)); last = z
    # a voice belongs to its last note: what older ones still had to say is dropped, and it sinks just before the next
    o = bytearray(); owner = {}
    starts = {(t, x[1]) for t, e in enumerate(ev) for x in e if x[0] == 1}
    for t, e in enumerate(ev[:N+60]):
        out = {}
        for x in e:
            if x[0] == 1: owner[x[1]] = t; out[x[1]] = x
        for x in e:
            if x[0] == 2 and x[1] not in out and owner.get(x[1]) == x[5]: out[x[1]] = x
        for v in range(11):
            if (t+1, v) in starts: out[v] = (2, v, 0, 0, 0, 0) if v not in out or out[v][0] == 2 else out[v]
        o.append(len(out)); o.append(0)
        for v, x in sorted(out.items()): o += struct.pack('>BBBBI', x[0] << 4 | v, x[2], min(255, round(x[3]*255)), x[4], x[5] if x[0] == 1 else 0)
    o += b'\0\0'*4; return bytes(o), sorted(heard), N
