"""assets/song.txt into what the two sound chips are told, a television frame at
a time: the YM2612 (six voices of four operators) and the PSG."""
import numpy as np
STEP = 7; N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
CH = {'Dm': ('D', 3), 'Bb': ('A#', 4), 'F': ('F', 4), 'C': ('C', 4), 'A': ('A', 4), 'Gm': ('G', 3)}
# algorithm, feedback, then each operator: detune, multiple, level, attack, decay, second decay, sustain, release
P = dict(lead=(4, 5, (3, 2, 30, 31, 8, 2, 3, 7), (0, 1, 13, 24, 6, 1, 1, 8), (5, 4, 38, 31, 10, 3, 4, 7), (1, 1, 17, 24, 6, 1, 1, 8)),
 bass=(0, 6, (0, 1, 34, 31, 12, 4, 4, 9), (3, 5, 46, 31, 15, 6, 5, 9), (0, 0, 30, 31, 9, 4, 3, 9), (0, 1, 9, 31, 8, 3, 2, 10)),
 pad=(4, 3, (3, 1, 40, 14, 6, 0, 2, 5), (0, 1, 27, 13, 5, 0, 1, 5), (5, 2, 44, 15, 6, 0, 2, 5), (2, 1, 29, 13, 5, 0, 1, 5)),
 stab=(4, 5, (3, 3, 28, 31, 12, 6, 4, 8), (0, 1, 22, 31, 12, 7, 3, 8), (1, 2, 32, 31, 13, 6, 4, 8), (0, 2, 26, 31, 13, 7, 3, 8)),
 kick=(7, 0, (0, 1, 2, 31, 13, 12, 3, 12), (0, 1, 127, 31, 31, 0, 15, 15), (0, 1, 127, 31, 31, 0, 15, 15), (0, 1, 127, 31, 31, 0, 15, 15)),
 snare=(4, 7, (0, 15, 4, 31, 4, 4, 2, 12), (0, 2, 14, 31, 17, 16, 2, 13), (0, 1, 24, 31, 16, 14, 3, 12), (0, 1, 8, 31, 18, 16, 3, 13)))
def patch(ch, name, pan=0xc0):
    alg, fb, *ops = P[name]; o = [(0xb0, fb << 3 | alg), (0xb4, pan | (0x12 if name in ('lead', 'pad') else 0))]
    for at, (dt, mul, tl, ar, d1, d2, sl, rr) in zip((0, 8, 4, 12), ops): o += [(0x30+at, dt << 4 | mul), (0x40+at, tl), (0x50+at, 0x40 | ar), (0x60+at, d1), (0x70+at, d2), (0x80+at, sl << 4 | rr), (0x90+at, 0)]
    return [(ch//3, r+ch % 3, v) for r, v in o]
def tune(ch, hz):
    b = 0
    while 144*hz*2**(21-b)/7670454 > 1300 and b < 7: b += 1
    f = int(round(144*hz*2**(21-b)/7670454)); return [(ch//3, 0xa4+ch % 3, b << 3 | f >> 8), (ch//3, 0xa0+ch % 3, f & 255)]
key = lambda ch, on: [(0, 0x28, (0xf0 if on else 0) | ch+(ch > 2))]
hz = lambda m: 440*2**((m-69)/12); note = lambda t: N[t[:-1]]+12*(int(t[-1])+1)
def psg(ch, m, v): n = min(1023, int(round(3579545/(32*hz(m))))); return [0x80 | ch << 5 | n & 15, n >> 4, 0x90 | ch << 5 | 15-min(15, max(0, v))]
def frames():
    L = [l.split() for l in open('assets/song.txt') if l.strip() and l[0] != '#']; out = []; lead = None; age = 0; hist = []
    start = [(0, 0x22, 0x0b), (0, 0x27, 0), (0, 0x2b, 0)]+[k for c in range(6) for k in key(c, 0)]+patch(0, 'lead', 0x80)+patch(1, 'lead', 0x40)+patch(2, 'bass')+patch(3, 'pad', 0x80)+patch(4, 'pad', 0x40); drum = None; voice = 'pad'
    for bar in range(len(L)//2):
        (ch, style), tn = L[2*bar], L[2*bar+1]; root, third = CH[ch]; r = N[root]; tones = [0, third, 7, 12]; low = r+36-(12 if r > 6 else 0)
        for s in range(16):
            for f in range(STEP):
                fm = start; start = []; ps = []; k = s*STEP+f; t = tn[s]; last = style == 'last'
                # lead: two voices a little apart, left and right
                if t not in '.-' and f == 0: fm += key(0, 0)+key(1, 0); lead = note(t); age = 0; fm += tune(0, hz(lead+.05))+tune(1, hz(lead-.05))+key(0, 1)+key(1, 1)
                elif t == '-' and f == 0: fm += key(0, 0)+key(1, 0); lead = None
                elif lead and age > 14: b = .16*np.sin(age*.62)*min(1, (age-14)/12); fm += tune(0, hz(lead+.05+b))+tune(1, hz(lead-.05+b))
                if last and k == 90: fm += key(0, 0)+key(1, 0)
                age += 1; hist.append(lead)
                # bass
                pat = {'ride': {0: 0, 3: 0, 6: 12, 8: 0, 10: 12, 11: 0, 14: 7}, 'dark': {0: 0, 8: 0}, 'rise': {i: 12*(i % 2) for i in range(16)}, 'storm': {i: (0, 0, 12, 0)[i % 4] for i in range(16)}, 'last': {0: 0}}[style]
                if s in pat and f == 0: fm += key(2, 0)+tune(2, hz(low+pat[s]))+key(2, 1)
                if s in pat and f == 5 and style in ('ride', 'storm', 'rise') and s+1 in pat: fm += key(2, 0)
                # chords: long ones, or struck
                want = 'stab' if style == 'storm' else 'pad'
                if f == 0 and s == 0 and want != voice: voice = want; fm += key(3, 0)+key(4, 0)+patch(3, want, 0x80)+patch(4, want, 0x40)
                if f == 0 and (s == 0 if want == 'pad' else s in (0, 3, 6, 10, 12)): fm += key(3, 0)+key(4, 0)+tune(3, hz(r+48+(12 if r < 5 else 0)+third))+tune(4, hz(r+48+(12 if r < 5 else 0)+7))+key(3, 1)+key(4, 1)
                if last and k == 84: fm += key(3, 0)+key(4, 0)+key(2, 0)
                # drums
                kick = s in {'ride': (0, 4, 8, 12, 14), 'dark': (0,), 'rise': (0, 4, 8, 10, 12, 13, 14, 15), 'storm': (0, 3, 4, 8, 11, 12), 'last': (0,)}[style]; snare = s in {'ride': (4, 12), 'dark': (), 'rise': (12, 14), 'storm': (4, 12, 15), 'last': ()}[style]
                name = 'snare' if snare else 'kick'
                if f == 0 and (kick or snare):
                    fm += key(5, 0)
                    if drum != name: fm += patch(5, name); drum = name
                    fm += tune(5, 196 if snare else 170)+key(5, 1); hit = name
                elif drum == 'kick' and f < 5 and (kick or snare): fm += tune(5, (170, 104, 72, 54, 46)[f])
                elif drum == 'snare' and f < 3 and snare: fm += tune(5, (196, 170, 160)[f])
                # PSG: broken chords, the lead again from afar, the brushes
                m = r+72+tones[k//3 % 4]-(12 if r > 6 else 0); v = {'ride': 7-f, 'dark': 5-f//2, 'rise': 3+k//14, 'storm': 7-f, 'last': max(0, 6-k//12)}[style]; ps += psg(0, m, v)
                e = hist[-22] if len(hist) > 22 else None; ps += psg(1, e, 6 if not last else max(0, 6-k//14)) if e else [0xbf]
                hat = 0 if last or style == 'dark' else (8 if s % 4 == 2 else 4 if s % 2 == 0 else 3)-f*(1 if s % 4 == 2 else 2)
                if snare: hat = 13-2*f
                if style == 'rise': hat = max(hat, 2+k//11-(k % 7))
                if last or bar == 6 and s < 12: hat = max(hat, 13-k//7)
                ps += [0xe4 if not snare else 0xe5, 0xf0 | 15-min(15, max(0, hat))]; out.append((fm, ps))
    return out
def stream(fr):
    """A frame: how many for the first half of the YM2612, register and value; for the second; for the PSG."""
    was = {}; o = []
    for fm, ps in fr:
        a = [(r, v) for p, r, v in fm if p == 0]; b = [(r, v) for p, r, v in fm if p == 1]
        # a voice is let go before its notes change and struck after: three passes keep it so
        off = [q for q in a if q[0] == 0x28 and q[1] < 16]; on = [q for q in a if q[0] == 0x28 and q[1] > 15]; a = [q for q in a if q[0] != 0x28]
        o.append(bytes([len(off)]+[v for q in off for v in q]+[len(a)]+[v for q in a for v in q]+[len(b)]+[v for q in b for v in q]+[len(on)]+[v for q in on for v in q]+[len(ps)]+ps))
    return o
