"""assets/song.txt and assets/sounds/ into what the sound chip holds: the instruments packed
nine bytes for sixteen (BRR), and for each of the eight voices a list of bars."""
import numpy as np, wave, subprocess, os
STEP = 7; BAR = 16*STEP; N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
CH = {}
for n in ('C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'): r = len(CH)//2; CH[n] = (r, 4); CH[n+'m'] = (r, 3)
note = lambda t: N[t[:-1]]+12*(int(t[-1])+1)
def read(): L = [l.split() for l in open('assets/song.txt') if l.strip() and l[0] != '#']; return list(zip(L[::2], L[1::2]))
def brr(x, loop):
    x = [int(round(v*16384*.9)) for v in x]; o = bytearray(); p1 = p2 = 0; n = len(x)//16; start = n-loop//16 if loop else -1
    for b in range(n):
        s = x[b*16:b*16+16]; best = None
        for f in ((0,) if b in (0, start) else (0, 1, 2, 3)):
            for sh in range(1, 13):
                a, c, e, q = p1, p2, 0, []
                for v in s:
                    p = 0 if f == 0 else a*15/16 if f == 1 else a*61/32-c*15/16 if f == 2 else a*115/64-c*13/16
                    d = max(-8, min(7, round((v-p)/((1 << sh)/2)))); y = max(-16384, min(16383, int(p+d*(1 << sh)/2))); e += (y-v)**2; q.append(d); a, c = y, a
                    if best and e >= best[0]: break
                else:
                    if best is None or e < best[0]: best = (e, f, sh, q, a, c)
        _, f, sh, q, p1, p2 = best; o.append(sh << 4 | f << 2 | (2 if loop else 0) | (b == n-1)); o += bytes((q[i] & 15) << 4 | q[i+1] & 15 for i in range(0, 16, 2))
    return bytes(o)
def sounds():
    out = {}; os.makedirs('build/brr', exist_ok=True)
    for l in open('assets/sounds/list.txt'):
        n, size, loop, nt = l.split(); src, dst = f'assets/sounds/{n}.wav', f'build/brr/{n}.bin'; w = wave.open(src, 'rb'); rate = w.getframerate(); raw = w.readframes(1 << 20)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src): open(dst, 'wb').write(brr(np.frombuffer(raw, '<i2')/32768, int(loop)))
        out[n] = (open(dst, 'rb').read(), int(loop)//16*9, float(nt), rate)
    return out
# who plays: the wave, attack, decay, sustain level, sustain rate, loudness left and right, trembling
I = dict(lead=('lead', 14, 4, 5, 6, 46, 40, 1), leadfar=('lead', 13, 4, 5, 8, 8, 20, 1), flute=('flute', 12, 3, 6, 4, 58, 50, 1), flutefar=('flute', 11, 3, 6, 6, 12, 26, 1), choirlead=('choir', 9, 2, 7, 0, 58, 50, 1), choirfar=('choir', 8, 2, 7, 4, 16, 30, 1),
 brass=('brass', 13, 3, 5, 5, 60, 48, 1), brassfar=('brass', 12, 3, 5, 8, 12, 26, 1), belllead=('bell', 15, 2, 5, 12, 52, 44, 0), bellfar=('bell', 15, 2, 5, 14, 14, 28, 0),
 strL=('strings', 8, 2, 7, 0, 44, 18, 0), strR=('strings', 8, 2, 7, 0, 18, 44, 0), choL=('choir', 7, 2, 7, 0, 46, 18, 0), choR=('choir', 7, 2, 7, 0, 18, 46, 0), stabL=('brass', 15, 4, 2, 20, 46, 20, 0), stabR=('brass', 15, 4, 2, 20, 20, 46, 0),
 harp=('harp', 15, 2, 4, 14, 24, 40, 0), harpsoft=('harp', 15, 2, 4, 14, 14, 26, 0), bell=('bell', 15, 3, 4, 16, 16, 30, 0), bass=('bass', 15, 2, 6, 10, 74, 74, 0), slap=('slap', 15, 2, 5, 12, 74, 74, 0), sub=('strings', 10, 2, 7, 0, 60, 60, 0),
 kick=('kick', 15, 0, 7, 0, 92, 92, 0), snare=('snare', 15, 0, 7, 0, 66, 62, 0), ghost=('snare', 15, 0, 7, 0, 22, 24, 0), hat=('hat', 15, 0, 7, 0, 18, 30, 0), tick=('hat', 15, 0, 7, 0, 9, 15, 0), crash=('crash', 15, 0, 7, 0, 40, 48, 0), drum=('drum', 15, 0, 7, 0, 84, 74, 0), drumsoft=('drum', 15, 0, 7, 0, 50, 60, 0))
def every(*v): return {i: v[i % len(v)] for i in range(16) if v[i % len(v)] is not None}
# a style: lead, chords (long, or the sixteenths they are struck at), bass and its half tones, broken chords (who, every, tones), drums as sixteen letters, brushes
Z = dict(dawn=('belllead', 'cho', 'sub', {0: 0}, ('harpsoft', 2, (0, 1, 2, 3, 4, 3, 2, 1)), '................', '................'),
 glow=('flute', 'str', 'bass', {0: 0, 6: 0, 8: 7, 14: 12}, ('harpsoft', 2, (0, 2, 3, 4, 5, 4, 3, 2)), 'k.......k.......', '....t.......t...'),
 march=('flute', 'str', 'bass', {0: 0, 3: 0, 6: 12, 8: 0, 11: 7, 14: 12}, ('harp', 1, (0, 2, 3, 2)), 'k..k..k.s..k..g.', 't.h.t.h.t.h.t.hh'),
 rise=('lead', 'str', 'bass', every(0, 12), ('harp', 1, (0, 1, 2, 3, 4, 5, 4, 3)), 'k.d.k.d.k.dds.ss', 't.t.h.h.hhhhhhhh'),
 hero=('brass', 'str', 'bass', {0: 0, 2: 0, 4: 0, 6: 12, 8: 0, 10: 0, 12: 7, 14: 12}, ('harp', 1, (0, 2, 3, 4)), 'k..k..k.s.k.k.g.', 't.hht.h.t.hht.h.'),
 wind=('lead', 'str', 'bass', every(0, None, 12, 0), ('harp', 1, (0, 1, 2, 3)), 'k.k.s..kk.k.s.gg', 'h.hhh.hhh.hhh.hh'),
 hold=('brass', 'str', 'bass', {0: 0}, ('harp', 1, (0, 1, 2, 3, 4, 5)), 'k...............', '................'), last=('brass', 'str', 'bass', {0: 0}, ('bell', 2, (0, 1, 2, 3, 4, 5)), 'k...............', '................'),
 deep=('choirlead', 'cho', 'sub', {0: 0}, ('bell', 4, (3, 4, 2, 5)), 'd.....e.........', '................'),
 lurk=('choirlead', 'str', 'bass', {0: 0, 3: 0, 6: 0, 8: 1, 10: 0, 14: -2}, ('harpsoft', 1, (0, 1, 2, 1)), 'k..e..e.s..e.de.', 't...t...t...t.t.'),
 funk=('flute', (2, 7, 10, 15), 'slap', {0: 0, 3: 12, 4: 0, 7: 10, 8: 12, 10: 0, 13: 7, 14: 10}, ('harpsoft', 1, (0, 3, 2, 4)), 'k..g..k.s.gk..k.', 't.hht.hht.hht.hh'),
 run=('lead', (0, 3, 6, 10, 12), 'slap', {0: 0, 2: 12, 3: 0, 5: 12, 6: 7, 8: 0, 10: 12, 11: 0, 13: 7, 14: 12}, ('harp', 1, (0, 2, 3, 4)), 'k..kk.g.s..kk.gs', 'h.hhh.hhh.hhh.hh'),
 strut=('brass', (2, 5, 10, 13), 'slap', {0: 0, 3: 0, 6: 10, 7: 12, 10: 0, 11: 12, 14: 7, 15: 10}, ('harpsoft', 1, (0, 3, 2, 3)), 'k..k..g.s..g.k..', 't.hht.hht.hht.hh'),
 sunny=('flute', (4, 6, 12, 14), 'bass', {0: 0, 3: 0, 6: 7, 8: 0, 11: 0, 14: 7}, ('harp', 1, (0, 2, 3, 4)), 'k..k....s..k..k.', 't.h.t.hht.h.t.hh'))
FAR = dict(lead='leadfar', flute='flutefar', choirlead='choirfar', brass='brassfar', belllead='bellfar'); SCENES = (0, 12, 26, 40, 54, 68); CRASH = (4, 8, 12, 16, 20, 26, 31, 40, 47, 54, 61, 68, 76, 81)
def bars():
    """for every bar, eight lists of (tick, note, who); note None stops the voice"""
    out = []; tail = []
    for b, ((ch, style), tune) in enumerate(read()):
        root, third = CH[ch]; lead, chord, bass, pat, (who, each, tones), drums, brush = Z[style]; assert len(tune) == 16, (b, tune); V = [[] for _ in range(8)]
        for s, t in enumerate(tune):
            if t == '-': V[0].append((s*STEP, None, lead))
            elif t != '.': V[0].append((s*STEP, note(t), lead))
        echo = tail+[(k+3*STEP, n, FAR[w]) for k, n, w in V[0]]; V[1] = [q for q in echo if q[0] < BAR]; tail = [(k-BAR, n, w) for k, n, w in echo if k >= BAR]
        low = root+36-(12 if root > 6 else 0)+(12 if bass == 'sub' else 0); V[2] = [(s*STEP, low+v-(12 if bass == 'sub' and low+v > 47 else 0), bass) for s, v in pat.items()]
        h = root+60-(12 if root > 4 else 0); pair = (h+third, h+7) if root < 5 or root > 8 else (h+third, h+12)
        for i, side in ((3, 'L'), (4, 'R')): V[i] = [(0, pair[i-3], chord+side)] if isinstance(chord, str) else [(s*STEP, pair[i-3], 'stab'+side) for s in chord]
        T = [0, third, 7, 12, 12+third, 19]; a = root+72-(12 if root > 4 else 0); V[5] = [(s*STEP, a+T[tones[s//each % len(tones)]], who) for s in range(0, 16, each)]
        V[6] = [(s*STEP, 69, dict(h='hat', t='tick')[c]) for s, c in enumerate(brush) if c != '.']
        if b in CRASH: V[6] = [(0, 69, 'crash')]+[q for q in V[6] if q[0] >= 5*STEP]
        V[7] = [(s*STEP, {'d': 69+(s % 3)*-2}.get(c, 69), dict(k='kick', s='snare', g='ghost', d='drum', e='drumsoft')[c]) for s, c in enumerate(drums) if c != '.']
        if style in ('last', 'hold'):
            for i in (0, 2, 3, 4): V[i].append((94, None, 'lead'))
            V[5] = [q for q in V[5] if q[0] < 80]
        out.append(V)
    return out
def build():
    S = sounds(); names = list(S); ins = list(I); B = bars(); note_at = {}; pats = {}; song = bytearray(); lists = [[] for _ in range(8)]; rows = []
    for V in B:
        for v in range(8):
            q = sorted(V[v], key=lambda e: e[0]); o = bytearray(); at = -1
            for k, n, who in q:
                if n is None: key = 0
                else: src = I[who][0]; key = note_at.setdefault((src, n), len(note_at)+1)
                o += bytes([k-at, key, ins.index(who)]); at = k
            o.append(255); o = bytes(o)
            if o not in pats: pats[o] = len(song); song += o
            lists[v].append(pats[o])
    assert len(note_at) < 255, len(note_at); lo, hi = [0], [0]
    for (src, n) in note_at: _, _, base, rate = S[src]; p = min(0x3fff, round(4096*rate/32000*2**((n-base)/12))); assert p < 0x3fff, (src, n); lo.append(p & 255); hi.append(p >> 8)
    def make(defs): open('build/sound.asm', 'w').write(''.join(f'!{k} = {v}\n' if k in ('ECHO', 'DIR', 'ESA', 'EDL', 'BAR', 'BARS') else f'{k} = ${v:04X}\n' for k, v in defs.items())+open('src/sound.asm').read()); os.path.exists('build/sound.bin') and os.remove('build/sound.bin'); r = subprocess.run(['../tools/asar/asar.exe', '--no-title-check', 'build/sound.asm', 'build/sound.bin'], capture_output=True, text=True); assert r.returncode == 0, r.stdout+r.stderr; return open('build/sound.bin', 'rb').read()
    at = 0x500; T = {}
    tab = dict(PITCH_LO=bytes(lo), PITCH_HI=bytes(hi), INS_L=bytes(I[i][5] for i in ins), INS_R=bytes(I[i][6] for i in ins), INS_S=bytes(names.index(I[i][0]) for i in ins), INS_A=bytes(0x80 | I[i][2] << 4 | I[i][1] for i in ins), INS_D=bytes(I[i][3] << 5 | I[i][4] for i in ins), INS_V=bytes(I[i][7] for i in ins), SINE=bytes(int(round(3*np.sin(k*np.pi/8))) & 255 for k in range(16)))
    body = bytearray()
    for k, v in tab.items(): T[k] = at+len(body); body += v
    T['ORDERS'] = at+len(body); o = T['ORDERS']+16; s0 = o+len(B)*16; body += b''.join((o+v*len(B)*2).to_bytes(2, 'little') for v in range(8))+b''.join((s0+p).to_bytes(2, 'little') for v in range(8) for p in lists[v])+song
    body += bytes(-(at+len(body)) % 256); d = at+len(body); w = d+len(names)*4; dir_ = b''; W = b''
    for n in names: b, loop, *_ = S[n]; dir_ += (w+len(W)).to_bytes(2, 'little')+(w+len(W)+len(b)-loop if loop else w+len(W)).to_bytes(2, 'little'); W += b
    body += dir_+W; end = at+len(body); edl = 5; esa = 0xff-edl*8; assert end <= esa << 8, (hex(end), hex(esa << 8))
    code = make(dict(T, ECHO=0x3b, DIR=d >> 8, ESA=esa, EDL=edl, BAR=BAR, BARS=len(B))); assert len(code) <= 0x300, len(code)
    print('sound: program', len(code), 'song', len(song), 'waves', len(W), 'free', (esa << 8)-end, 'notes', len(note_at)); return code+bytes(0x300-len(code))+bytes(body), len(B)
