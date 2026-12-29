"""assets/song.txt into what the sound chip is told, a picture at a time (the YM2610: four
voices of four operators, three square waves, six short samples and a long one), and assets/sounds/
into the two ways that chip has of writing a sample in four bits."""
import numpy as np, wave, glob, os
STEP = 7; N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; CLK = 8e6
CH = dict(Em=('E', 3), C=('C', 4), Am=('A', 3), B=('B', 4), D=('D', 4), E=('E', 4), G=('G', 4), Bm=('B', 3), F=('F', 4)); hz = lambda m: 440*2**((m-69)/12); note = lambda t: N[t[:-1]]+12*(int(t[-1])+1)
STEPS = [16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552]
def write_a(x):      # 12 bits, 18.5 kHz
    v = i = 0; o = []
    for s in (x*2040).astype(int).tolist():
        q = STEPS[i]; d = s-v; m = min(7, abs(d)*4//q); d2 = (2*m+1)*q//8; n = m | 8*(d < 0); w = v-d2 if d < 0 else v+d2
        while abs(w) > 2047 and m: m -= 1; d2 = (2*m+1)*q//8; n = m | 8*(d < 0); w = v-d2 if d < 0 else v+d2
        v = w; i = max(0, min(48, i+(-1, -1, -1, -1, 2, 5, 7, 9)[m])); o.append(n)
    return o
def write_b(x):      # 16 bits, any speed
    v = 0; q = 127; o = []
    for s in (x*32000).astype(int).tolist(): d = s-v; m = min(7, abs(d)*4//q); d2 = (2*m+1)*q//8; v = max(-32768, min(32767, v-d2 if d < 0 else v+d2)); q = max(127, min(24576, q*(57, 57, 57, 57, 77, 102, 128, 153)[m]//64)); o.append(m | 8*(d < 0))
    return o
def samples():
    rom = bytearray(256); at = {}
    for f in sorted(glob.glob('assets/sounds/*.wav')):
        n = os.path.basename(f)[:-4]; w = wave.open(f); x = np.frombuffer(w.readframes(1 << 24), '<i2')/32768.; b = n.startswith('choir'); q = (write_b if b else write_a)(x); q += [0, 8]*((-len(q) % 512)//2+1); q = q[:len(q)//512*512]
        a = len(rom)//256; rom += bytes(q[i] << 4 | q[i+1] for i in range(0, len(q), 2)); at[n] = a, len(rom)//256-1, w.getframerate()
    while len(rom) % 0x80000: rom.append(0x80)
    return bytes(rom), at
# algorithm, feedback, then each operator: detune, multiple, level, attack, decay, second decay, sustain, release
V = dict(lead=(4, 5, (3, 2, 28, 31, 8, 2, 3, 7), (0, 1, 10, 24, 6, 1, 1, 8), (5, 4, 36, 31, 10, 3, 4, 7), (1, 1, 14, 24, 6, 1, 1, 8)), bell=(4, 2, (0, 4, 36, 31, 12, 5, 4, 5), (0, 1, 13, 31, 9, 5, 2, 5), (3, 7, 46, 31, 14, 6, 5, 5), (1, 2, 20, 31, 10, 5, 3, 5)),
 bass=(0, 6, (0, 1, 32, 31, 12, 4, 4, 9), (3, 5, 44, 31, 15, 6, 5, 9), (0, 0, 28, 31, 9, 4, 3, 9), (0, 1, 9, 31, 8, 3, 2, 10)), slap=(2, 6, (0, 3, 34, 31, 16, 8, 4, 10), (0, 1, 24, 31, 13, 5, 3, 10), (3, 1, 28, 31, 18, 7, 6, 10), (0, 1, 10, 31, 10, 4, 3, 10)), brass=(4, 6, (0, 1, 26, 22, 10, 2, 3, 8), (0, 1, 11, 26, 8, 2, 2, 8), (3, 1, 30, 20, 10, 2, 3, 8), (1, 2, 16, 26, 8, 2, 2, 8)))
VOICE = (0, 1), (0, 2), (1, 1), (1, 2)      # port and number of the four
def patch(c, n, pan): p, k = VOICE[c]; alg, fb, *ops = V[n]; o = [(p, 0xb0+k, fb << 3 | alg), (p, 0xb4+k, pan)]; return o+[(p, r+a+k, v) for a, (dt, mul, tl, ar, d1, d2, sl, rr) in zip((0, 8, 4, 12), ops) for r, v in ((0x30, dt << 4 | mul), (0x40, tl), (0x50, 0x40 | ar), (0x60, d1), (0x70, d2), (0x80, sl << 4 | rr), (0x90, 0))]
key = lambda c, on: [(0, 0x28, (0xf0 if on else 0) | VOICE[c][0] << 2 | VOICE[c][1])]
def tune(c, f):
    b = 1
    while 144*f*2**(21-b)/CLK > 1300 and b < 7: b += 1
    n = round(144*f*2**(21-b)/CLK); p, k = VOICE[c]; return [(p, 0xa4+k, b << 3 | n >> 8), (p, 0xa0+k, n & 255)]
def square(c, m, v): n = int(np.clip(round(CLK/64/hz(m)), 1, 4095)); return [(0, c*2, n & 255), (0, c*2+1, n >> 8), (0, 8+c, v)]
def hit(c, s, vol, pan): a, b, _ = s; return [(1, 0, 0x80 | 1 << c), (1, 8+c, pan | vol), (1, 0x10+c, a & 255), (1, 0x18+c, a >> 8), (1, 0x20+c, b & 255), (1, 0x28+c, b >> 8), (1, 0, 1 << c)]
def long(s, vol): a, b, r = s; d = round(r*65536/(CLK/144)); return [(0, 0x10, 1), (0, 0x10, 0), (0, 0x11, 0xc0), (0, 0x12, a & 255), (0, 0x13, a >> 8), (0, 0x14, b & 255), (0, 0x15, b >> 8), (0, 0x19, d & 255), (0, 0x1a, d >> 8), (0, 0x1b, vol), (0, 0x10, 0x80)]
L, R, M = 0x80, 0x40, 0xc0
# bass (sixteenth: half tones), kick, snare, hats, guitar (long, short), its voices, choir, squares
S = dict(deep=({0: 0, 6: 0, 8: 7, 14: 12}, (0,), (), (), (), (), 'bell', 'bass', 150, 9), fall=({0: 0, 3: 0, 6: 12, 8: 0, 11: 7, 14: 12}, (0, 6, 8), (4, 12), (2, 6, 10, 14), (), (), 'bell', 'bass', 150, 10), rise=({i: 12*(i & 1) for i in range(16)}, (0, 4, 8, 10, 12, 14), (8, 12, 13, 14, 15), (0, 2, 4, 6), (), (0, 4, 8, 10, 12, 13, 14, 15), 'lead', 'bass', 170, 10),
 run=({i: (0, 0, 12, 0, 0, 12, 0, 10)[i % 8] for i in range(16)}, (0, 3, 6, 8, 11, 14), (4, 12), tuple(range(0, 16, 2)), (), (0, 1, 3, 4, 6, 7, 9, 10, 12, 13, 15), 'lead', 'slap', 120, 8), jaws=({0: 0, 4: 0, 8: 0, 10: 1, 12: 0}, (0, 4, 8, 12), (0, 4, 8, 12), (), (), (0, 4, 8), 'brass', 'slap', 0, 0),
 drive=({i: 12*(i % 4 == 2) for i in range(0, 16, 2)}, (0, 4, 8, 12), (4, 12), (2, 6, 10, 14), (), (), 'lead', 'bass', 140, 10), gut=({0: 0, 7: 1, 10: 0, 14: 12}, (0, 10), (8,), (), (), (), 'bell', 'bass', 190, 8),
 fight=({0: 0, 2: 0, 3: 12, 6: 0, 8: 0, 10: 12, 11: 0, 14: 10}, (0, 3, 8, 10), (4, 12), tuple(range(0, 16, 2)), (), (0, 2, 3, 6, 8, 10, 11, 14), 'lead', 'slap', 0, 9), float=({0: 0, 8: 7}, (0,), (), (4, 12), (), (), 'bell', 'bass', 180, 11),
 parade=({0: 0, 4: 7, 8: 12, 12: 7}, (0, 8), (4, 12), (2, 6, 10, 14), (), (2, 6, 10, 14), 'lead', 'slap', 100, 10),
 hymn=({0: 0, 3: 0, 6: 12, 8: 0, 10: 12, 11: 0, 14: 7}, (0, 3, 8, 11), (4, 12), tuple(range(0, 16, 2)), (0,), (), 'lead', 'bass', 170, 10), last=({0: 0}, (0,), (), (), (0,), (), 'lead', 'bass', 190, 10))
def read(): q = [l.split() for l in open('assets/song.txt') if l.strip() and l[0] != '#']; return list(zip(q[::2], q[1::2]))
def frames(at):
    out = []; voice = {}; lead = None; age = 0; first = [(0, 7, 0x38), (0, 0x27, 0), (0, 0x1c, 0), (0, 0x10, 1), (1, 0, 0xbf), (1, 1, 56)]+[(0, 8+c, 0) for c in range(3)]+[k for c in range(4) for k in key(c, 0)]; echo = [(None, 0)]*22
    for bar, ((ch, style), tn) in enumerate(read()):
        crash = '!' in ch; fill = '~' in ch; ch = ch.strip('!~'); root, third = CH[ch]; r = N[root]; low = r+36-(12 if r > 5 else 0); pat, kick, snare, hats, longs, chugs, lv, bv, choir, sq = S[style]; assert len(tn) == 16; g = 'Em' if ch == 'E' else ch
        for s in range(16):
            for f in range(STEP):
                w = first; first = []; k = s*STEP+f; t = tn[s]
                if k == 0:
                    for c, v, pan in ((0, bv, M), (1, lv, L), (2, lv, R), (3, 'brass', M)):
                        if voice.get(c) != v: voice[c] = v; w = w+key(c, 0)+patch(c, v, pan)
                    if crash: w += hit(3, at['crash'], 27, M)
                    if choir: w += long(at['choir-'+ch], choir)
                    else: w += [(0, 0x10, 1)]
                    if style == 'jaws': w += hit(3, at['roar'], 31, M)
                if k == 0 and style == 'rise': w += hit(3, at['sweep'], 25, M)
                if f == 0:
                    if t not in '.-': lead = note(t); age = 0; w += key(1, 0)+key(2, 0)+tune(1, hz(lead+.05))+tune(2, hz(lead-.05))+key(1, 1)+key(2, 1)
                    elif t == '-': w += key(1, 0)+key(2, 0); lead = None
                    if s in pat: w += key(0, 0)+tune(0, hz(low+pat[s]))+key(0, 1)
                    if s in kick: w += hit(0, at['kick'], 31, M)
                    if s in snare: w += hit(1, at['snare'], (20+s//2 if style == 'rise' else 29), M)
                    if s in hats: w += hit(2, at['open' if s % 8 == 6 else 'hat'], 20 if s % 4 else 23, R)
                    if fill and s > 11: w += hit(2, at['tom' if s < 14 else 'tomlow'], 28, L)
                    if style == 'jaws' and s == 12: w += hit(2, at['crash'], 31, M)+hit(4, at['tomlow'], 31, M)
                    if s in longs: w += hit(4, at['long0-'+g], 27, L)+hit(5, at['long1-'+g], 27, R)
                    if s in chugs and not (style == 'jaws' and s == 12): kind = 'long' if style in ('jaws', 'rise') and s in (0, 4, 8) or (style == 'run' and s in (3, 6, 15)) else 'chug'; v = dict(rise=24, jaws=25, fight=27).get(style, 28); w += hit(4, at[f'{kind}0-{g}'], v, L)+hit(5, at[f'{kind}1-{g}'], v, R)
                    if style in ('hymn', 'jaws', 'parade') and s in (0, 6, 12): w += key(3, 0)+tune(3, hz(r+48+(12 if r < 5 else 0)+third))+key(3, 1)
                if style == 'last' and k == 0: w += key(3, 0)+tune(3, hz(r+60+third))+key(3, 1)
                if lead and age > 14 and lv == 'lead': b = .16*np.sin(age*.62)*min(1, (age-14)/12); w += tune(1, hz(lead+.05+b))+tune(2, hz(lead-.05+b))
                age += 1; tones = [0, third, 7, 12, 12+third, 7]      # the squares: a broken chord, and itself again, late and low
                now = (r+60+tones[(s*2+(f > 3)) % 6]+(12 if style in ('rise', 'last') and s % 4 > 1 else 0), max(0, sq-(f % 4)*2-(k//16 if style == 'last' else 0)) if sq else 0); echo.append(now)
                for c, (d, lose) in enumerate(((0, 0), (10, 3), (21, 5))):
                    m, v = echo[-1-d]
                    if m: w += square(c, m, max(0, v-lose))
                if style == 'last' and k == 96: w += key(0, 0)+key(1, 0)+key(2, 0)+key(3, 0)
                out.append(w)
    return out
def stream(fr):      # in banks of 16 KB: how many for each port, then number and value; 255 = the next bank
    o = bytearray(); left = 16384; was = {}
    for w in fr:
        keep = []
        for q in w:      # a square wave's number that has not changed is not written again
            if q[0] or q[1] > 10 or was.get(q[1]) != q[2]: keep.append(q)
            if not q[0]: was[q[1]] = q[2]
        w = keep
        a = [q for q in w if not q[0]]; b = [q for q in w if q[0]]; q = bytes([len(a)])+bytes(v for _, r, d in a for v in (r, d))+bytes([len(b)])+bytes(v for _, r, d in b for v in (r, d)); assert len(a) < 255
        if len(q)+1 > left: o += bytes([255]*left); left = 16384
        o += q; left -= len(q)
        if not left: left = 16384
    return bytes(o)
