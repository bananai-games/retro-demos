"""assets/song.txt into what the sound chip is told, a television frame at a
time; and, for whoever has no console at hand, that chip in numbers (`wav`)."""
import numpy as np
CPU = 1789773; STEP = 6
NAMES = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
CHORDS = {'Dm': ('D', 3), 'Bb': ('A#', 4), 'F': ('F', 4), 'C': ('C', 4), 'A': ('A', 4), 'Gm': ('G', 3), 'Am': ('A', 3), 'G': ('G', 4)}
def hz(m): return 440*2**((m-69)/12)
def note(t): return NAMES[t[:-1]]+12*(int(t[-1])+1)
def pulse(m, bend=0): return int(round(CPU/(16*hz(m+bend))-1))
def frames():
    """Per frame: 4000 4002 4003 | 4004 4006 4007 | 4008 400A 400B | 400C 400E."""
    lines = [l.split() for l in open('assets/song.txt') if l.strip() and l[0] != '#']; out = []; lead, age = None, 0; hist = []
    was = None
    for bar in range(len(lines)//2):
        (ch, style), tune = lines[2*bar], lines[2*bar+1]; root, third = CHORDS[ch]; r = NAMES[root]; tones = [0, third, 7, 12]; after = was; was = style
        for s in range(16):
            t = tune[s]
            if t == '-': lead = None
            elif t != '.': lead, age = note(t), 0
            for f in range(STEP):
                k = s*STEP+f; calm = style in ('calm', 'moon', 'end'); end = style in ('last', 'end')
                # Lead: a thin start, then fuller; it trembles when held.
                if lead is None: p1 = (0x30, 0, 0)
                else:
                    v = (max(6, 12-age//5) if calm else max(7, 14-age//4)); bend = .22*np.sin(age*.75)*min(1, max(0, age-10)/10); duty = 2 if calm else (1 if age < 3 else 2)
                    if style == 'half': duty = 1
                    if style == 'groove': duty = 0 if age < 4 else 1
                    if style == 'last' and s >= 10: v = max(0, v-(s-10)*2)
                    if style == 'end': v = max(0, v-k//9)
                    n = pulse(lead, bend); p1 = (duty << 6 | 0x30 | v, n & 255, n >> 8)
                hist.append(p1); age += 1
                # The second voice: chords broken into quick notes, and the lead again, later and softer.
                if calm:
                    up = [0, 2, 3, 2, 1, 2, 3, 2][s % 8]; m = r+60+tones[up]; v = max(0, 7-f); n = pulse(m); p2 = (0x40 | 0x30 | v, n & 255, n >> 8)
                    if style == 'end': p2 = (0x70 | max(0, v-s//2), *p2[1:])
                    elif f >= 4 and len(hist) > 24 and (hist[-25][0] & 15): e = hist[-25]; p2 = (e[0] & 0xf0 | (e[0] & 15)//4+1, e[1], e[2])
                elif style == 'rise':
                    m = r+48+tones[k//2 % 4]+12*(k//24 % 2)+k/24; n = pulse(m); p2 = (0x30 | min(11, 3+k//10), n & 255, n >> 8)
                elif style == 'groove':
                    echo = hist[-19] if len(hist) > 19 else hist[-1]
                    if s in (2, 6, 10, 13): m = r+48+tones[k//2 % 3]; n = pulse(m); p2 = (0x70 | 9-f, n & 255, n >> 8)
                    else: p2 = (echo[0] & 0xf0 | (echo[0] & 15)//3, echo[1], echo[2])
                elif style == 'half':
                    m = r+48+[0, third, 7, 12, 12+third, 19, 12+third, 12][s % 8]; n = pulse(m); p2 = (0xb0 | max(2, 8-f), n & 255, n >> 8)
                else:
                    m = r+60+tones[k//2 % 4]; hit = s % 4 != 0; v = (8-f if hit else 5-f); n = pulse(m); p2 = ((k//48 % 2) << 6 | 0x30 | max(1, v), n & 255, n >> 8)
                    if style == 'last' and s > 8: p2 = (0x30 | max(0, 10-s), n & 255, n >> 8)
                # Bass, with a drum in it: the note falls from high at each kick.
                kick = s in {'moon': (), 'end': (), 'calm': (0, 8), 'groove': (0, 3, 8, 11), 'half': (0, 6, 10)}.get(style, (0, 4, 8, 12, 14)); low = r+36-(12 if r > 6 else 0)
                if style in ('moon', 'end'): m, on = low, s < 14
                elif style == 'groove': m, on = low+{0: 0, 3: 0, 6: 12, 8: 0, 10: 3, 11: 7, 14: 12}.get(s, 0), s in (0, 3, 6, 8, 10, 11, 14) and f < 5
                elif style == 'half': m, on = low+(7 if s >= 13 else 0), s not in (5, 9)
                elif calm: m, on = low+(7 if s in (6, 7) else 0), s % 8 < 6
                elif style == 'rise': m, on = low+(12 if k//6 % 2 else 0), True
                else: m, on = low+(12 if s % 4 == 2 else 7 if s in (7, 15) else 0), f < 5 or s % 2 == 0
                if kick and f < 3: m, on = [57, 45, 36][f], True
                if style == 'last' and s > 9 or style == 'end' and s > 5: on = False
                n = int(round(CPU/(32*hz(m))-1)); tri = (0x81 if on else 0x80, n & 255, n >> 8)
                # Noise: a snare on two and four, hats between, a roll that rises.
                snare = s == 8 if style == 'half' else s % 8 == 4 if not calm else style == 'calm' and s == 8 and after == 'calm'
                if style == 'rise': noi = (0x30 | min(12, 1+k//8 if k % (12 if k < 48 else 6) < 4 else 0), 10-k//12)
                elif snare: noi = (0x30 | max(0, (11 if not calm else 6)-f*2), 5 if f < 2 else 7)
                elif style in ('groove', 'half'): noi = (0x30 | max(0, (5 if s % 4 == 2 else 2 if s % 2 == 0 else 0)-f), 1 if style == 'half' else 3)
                elif style in ('run', 'lift') or style == 'last' and s < 9: noi = (0x30 | max(0, (6 if s % 4 == 2 else 3)-f*2), 1 if s % 4 == 2 else 0)
                else: noi = (0x30 | max(0, (3 if s % 4 == 2 and style == 'calm' else 0)-f), 0)
                if after == 'rise' and s < 10: noi = (0x30 | max(noi[0] & 15, 12-k//5), 8 if k < 30 else noi[1])
                out.append((*p1, *p2, *tri, *noi))
    return out
REGS = [0, 2, 3, 4, 6, 7, 8, 10, 11, 12, 14]
def stream(fr):
    """Only what changes: how many, then register and value. 0xff: the next bank."""
    was = [None]*11; out = []
    for f in fr:
        ch = [i for i in range(11) if f[i] != was[i]]; out.append(bytes([len(ch)]+[b for i in ch for b in (REGS[i], f[i] | (0xf8 if REGS[i] in (3, 7, 11) else 0))])); was = list(f)
    return out
def wav(fr, path, rate=48000, fps=60.0988):
    import wave
    over = 4; R = rate*over; n = int(len(fr)/fps*R); idx = np.minimum((np.arange(n)/R*fps).astype(int), len(fr)-1); a = np.array(fr); mix = {}
    duty = np.array([[0,1,0,0,0,0,0,0],[0,1,1,0,0,0,0,0],[0,1,1,1,1,0,0,0],[1,0,0,1,1,1,1,1]])
    for c in (0, 3):
        per = (a[:, c+1]+256*a[:, c+2]+1); ph = np.cumsum(CPU/16/per[idx]/R); mix[c] = duty[a[idx, c] >> 6, (ph*8).astype(int) % 8]*(a[idx, c] & 15)*(per[idx] > 8)
    per = (a[:, 7]+256*a[:, 8]+1); on = a[idx, 6] > 0x80; ph = np.cumsum(np.where(on, CPU/32/per[idx]/R, 0)); q = (ph*32).astype(int) % 32; tri = np.where(q < 16, 15-q, q-16)
    P = [4, 8, 16, 32, 64, 96, 128, 160, 202, 254, 380, 508, 762, 1016, 2034, 4068]; seq = np.empty(32767, int); r = 1
    for i in range(32767): seq[i] = r & 1 ^ 1; r = r >> 1 | ((r ^ r >> 1) & 1) << 14
    # Several steps of the noise fall in one sample: their mean.
    cum = np.concatenate([[0], np.cumsum(seq)]); ph = np.cumsum(CPU/np.array(P)[a[idx, 10]]/R); at = lambda v: (v//32767)*cum[-1]+cum[(v % 32767).astype(int)]
    p0 = np.concatenate([[0], ph[:-1]]); k0, k1 = np.floor(p0), np.maximum(np.floor(ph), np.floor(p0)+1); noi = (at(k1)-at(k0))/(k1-k0)*(a[idx, 9] & 15)
    p = mix[0]+mix[3]; y = np.where(p > 0, 95.88/(8128/np.maximum(p, 1e-9)+100), 0); d = tri/8227+noi/12241; y = y+np.where(d > 0, 159.79/(1/np.maximum(d, 1e-9)+100), 0)
    y = np.convolve(y, np.hanning(over*2+1)/np.hanning(over*2+1).sum(), 'same')[::over]; lp = np.empty_like(y); s = y[0]; c = 1-np.exp(-2*np.pi*40/rate)
    for i, v in enumerate(y): s += c*(v-s); lp[i] = v-s
    lp *= .85/np.abs(lp).max(); w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((lp*32767).astype('<i2').tobytes())
if __name__ == '__main__':
    f = frames(); s = stream(f); print(len(f), 'frames', sum(map(len, s)), 'bytes'); wav(f, 'build/song.wav')
