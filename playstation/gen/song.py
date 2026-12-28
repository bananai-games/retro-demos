"""assets/song.txt and assets/sounds/ into what the sound chip and its player want: the instruments
packed sixteen bytes for twenty-eight (ADPCM), and for each of fifteen voices a list of bars."""
import numpy as np, wave, os, data
STEP = 7; BAR = 16*STEP; VOICES = 15; N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
CH = {}
for n in ('C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'): r = len(CH)//2; CH[n] = (r, 4); CH[n+'m'] = (r, 3)
note = lambda t: N[t[:-1]]+12*(int(t[-1])+1)
def read(): L = [l.split() for l in open('assets/song.txt') if l.strip() and l.split()[0] not in ('#',) ]; return list(zip(L[::2], L[1::2]))
def pack(x, loop):
    """every block of 28 tries five guesses and thirteen sizes at once, and keeps the nearest"""
    K0 = np.repeat(np.array((0, 60, 115, 98, 122)), 13); K1 = np.repeat(np.array((0, 0, -52, -55, -60)), 13); sh = np.tile(np.arange(13), 5); st = 1 << (12-sh); x = np.rint(x*32000).astype(int); n = len(x)//28; start = n-loop//28 if loop else -1; o = bytearray(16); p1 = p2 = 0      # a silent block first
    for b in range(n):
        m = 13 if b in (0, start) else 65; a, c = np.full(m, p1), np.full(m, p2); e = np.zeros(m); q = np.zeros((28, m), int); s = st[:m]
        for i, v in enumerate(x[b*28:b*28+28]): p = (a*K0[:m]+c*K1[:m]+32) >> 6; d = np.clip(np.rint((v-p)/s), -8, 7).astype(int); y = np.clip(p+d*s, -32768, 32767); e += (y-v)**2; q[i] = d; a, c = y, a
        k = int(e.argmin()); p1, p2 = int(a[k]), int(c[k]); f = 0
        if loop: f = 4 if b == start else 0
        if b == n-1: f |= 3 if loop else 1
        o += bytes((int(sh[k]) | (k//13) << 4, f))+bytes(int(q[i, k]) & 15 | (int(q[i+1, k]) & 15) << 4 for i in range(0, 28, 2))
    return bytes(o)
def sounds():
    out = {}; os.makedirs('build/adpcm', exist_ok=True)
    for l in open('assets/sounds/list.txt'):
        n, size, loop, nt = l.split(); src, dst = f'assets/sounds/{n}.wav', f'build/adpcm/{n}.bin'; w = wave.open(src, 'rb'); rate = w.getframerate(); raw = w.readframes(1 << 20)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src): open(dst, 'wb').write(pack(np.frombuffer(raw, '<i2')/32768, int(loop)))
        out[n] = (open(dst, 'rb').read(), float(nt), rate)
    return out
def env(a, d=11, level=15, s=None, r=11):
    """attack straight, by its slowness; decay to a level; then held, or let go by its slowness; release"""
    return a << 10 | d << 4 | level, (31 << 8 if s is None else 0xc000 | s << 8) | 0x20 | r
# who plays: the wave, its shape, loudness left and right, how much of the hall, trembling
I = dict(lead=('lead', env(6, 13, 11, 17, 11), 60, 52, 1, 1), leadfar=('lead', env(8, 13, 9, 16, 12), 7, 19, 1, 1), flute=('flute', env(9, 13, 12, 18, 12), 70, 60, 1, 1), flutefar=('flute', env(10, 13, 12, 17, 12), 12, 26, 1, 1),
 choirlead=('choir', env(11, 14, 14, None, 13), 60, 54, 1, 1), choirfar=('choir', env(12, 14, 14, 17, 13), 16, 30, 1, 1), brass=('brass', env(7, 13, 11, 18, 11), 78, 66, 1, 1), brassfar=('brass', env(9, 13, 10, 16, 12), 12, 26, 1, 1), belllead=('bell', env(2, 14, 8, 16, 13), 58, 48, 1, 0), bellfar=('bell', env(2, 14, 8, 15, 13), 14, 30, 1, 0), guitarlead=('guitar', env(2, 14, 11, 18, 11), 104, 88, 1, 1), guitarfar=('guitar', env(2, 14, 10, 16, 12), 14, 32, 1, 1),
 str0=('strings', env(12, 14, 14, None, 13), 36, 16, 1, 0), str1=('strings', env(12, 14, 14, None, 13), 26, 26, 1, 0), str2=('strings', env(12, 14, 14, None, 13), 16, 36, 1, 0), cho0=('choir', env(13, 14, 14, None, 13), 38, 16, 1, 0), cho1=('choir', env(13, 14, 14, None, 13), 27, 27, 1, 0), cho2=('choir', env(13, 14, 14, None, 13), 16, 38, 1, 0),
 stab0=('brass', env(3, 12, 5, 13, 10), 52, 22, 1, 0), stab1=('brass', env(3, 12, 5, 13, 10), 36, 36, 1, 0), stab2=('brass', env(3, 12, 5, 13, 10), 22, 52, 1, 0), strum0=('guitar', env(2, 12, 7, 14, 10), 66, 30, 1, 0), strum1=('guitar', env(2, 12, 7, 14, 10), 48, 48, 1, 0), strum2=('guitar', env(2, 12, 7, 14, 10), 30, 66, 1, 0),
 harp=('harp', env(2, 14, 8, 15, 12), 24, 42, 1, 0), harpsoft=('harp', env(2, 14, 8, 15, 12), 15, 28, 1, 0), harpleft=('harp', env(2, 14, 8, 15, 12), 26, 10, 1, 0), bell=('bell', env(2, 14, 8, 15, 13), 16, 32, 1, 0), bellleft=('bell', env(2, 14, 8, 15, 13), 24, 10, 1, 0), bass=('bass', env(3, 14, 12, 16, 10), 62, 62, 0, 0), slap=('slap', env(2, 14, 11, 15, 10), 98, 98, 0, 0), sub=('strings', env(11, 14, 14, None, 13), 50, 50, 0, 0),
 kick=('kick', env(0), 96, 96, 0, 0), snare=('snare', env(0), 66, 62, 1, 0), clap=('clap', env(0), 44, 60, 1, 0), ghost=('snare', env(0), 20, 24, 0, 0), hat=('hat', env(0), 18, 32, 0, 0), tick=('hat', env(0), 9, 16, 0, 0), open=('open', env(0), 20, 30, 0, 0), crash=('crash', env(0), 40, 50, 1, 0), sweep=('sweep', env(0), 50, 42, 1, 0), drum=('drum', env(0), 84, 72, 1, 0), drumsoft=('drum', env(0), 46, 58, 1, 0))
def every(*v): return {i: v[i % len(v)] for i in range(16) if v[i % len(v)] is not None}
# a style: lead, chords (their sound; long, or the sixteenths they are struck at), bass and its half tones, broken chords (who, every, tones) twice, drums and brushes as sixteen letters
Z = dict(night=('belllead', 'cho', 0, 'sub', {0: 0}, ('harpsoft', 2, (0, 1, 2, 3, 4, 3, 2, 1)), None, '................', '................'),
 pulse=('flute', 'str', 0, 'bass', {0: 0, 6: 0, 8: 7, 14: 12}, ('harpsoft', 1, (0, 2, 3, 4)), None, 'k.......k.......', 't...t...t...t.t.'),
 drive=('lead', 'str', 0, 'bass', every(0, None, 12, 0), ('harp', 1, (0, 2, 3, 4)), ('bellleft', 4, (3, 5, 4, 5)), 'k...s..kk...s..g', 't.h.t.o.t.h.t.oh'),
 swell=('brass', 'str', 0, 'bass', every(0, 12), ('harp', 1, (0, 1, 2, 3, 4, 5, 4, 3)), ('harpleft', 1, (3, 4, 5, 4, 3, 2, 1, 2)), 'k.d.k.d.k.dds.ss', 't.t.h.h.hhhhhhhh'),
 sail=('flute', 'str', 0, 'bass', {0: 0, 3: 0, 6: 7, 8: 0, 11: 0, 14: 12}, ('harp', 1, (0, 2, 3, 4, 5, 4, 3, 2)), ('strum', (4, 6, 12, 14), None), 'k..k....s..k..k.', 't.h.t.hht.h.t.hh'),
 crest=('brass', 'str', 0, 'bass', {0: 0, 2: 0, 4: 0, 6: 12, 8: 0, 10: 0, 12: 7, 14: 12}, ('harp', 1, (0, 2, 3, 4)), ('bellleft', 2, (3, 4, 5, 4)), 'k..k..k.c.k.k.g.', 't.hot.h.t.hot.ho'),
 hold=('brass', 'str', 0, 'bass', {0: 0}, ('harp', 1, (0, 1, 2, 3, 4, 5)), ('bellleft', 2, (3, 4, 5)), 'k...............', '................'), last=('brass', 'str', 0, 'bass', {0: 0}, ('bell', 2, (0, 1, 2, 3, 4, 5)), ('harpleft', 1, (0, 2, 3, 4)), 'k...............', '................'),
 cave=('choirlead', 'cho', 0, 'sub', {0: 0}, ('bell', 4, (3, 4, 2, 5)), ('harpleft', 8, (0, 1)), 'd.....e.........', '................'),
 hunt=('lead', 'str', 0, 'slap', {0: 0, 2: 0, 3: 12, 5: 0, 6: 0, 8: 0, 10: 0, 11: 12, 13: 10, 14: 7}, ('harpsoft', 1, (0, 1, 2, 1)), ('stab', (0, 3, 6, 10, 12), None), 'k..k.kd.s..k.kde', 't.tht.tht.tht.hh'),
 slide=('guitarlead', 'strum', (2, 7, 10, 15), 'slap', {0: 0, 3: 12, 4: 0, 7: 10, 8: 12, 10: 0, 13: 7, 14: 10}, ('harpsoft', 1, (0, 3, 2, 4)), None, 'k..g..k.s.gk..k.', 't.hht.hot.hht.hh'),
 rush=('lead', 'str', 0, 'bass', every(0, 0, 12, 0), ('harp', 1, (0, 2, 3, 4)), ('stab', (0, 3, 6, 10, 12), None), 'k.k.c..kk.k.c.gg', 'h.oh.ho.h.oh.hoh'),
 glass=('flute', 'cho', 0, 'bass', {0: 0, 8: 7, 14: 10}, ('bell', 2, (0, 2, 4, 3, 5, 4, 2, 1)), ('harpleft', 1, (0, 1, 2, 3)), 'k.........k.....', '....t.......t...'),
 strut=('guitarlead', 'stab', (2, 5, 10, 13), 'slap', {0: 0, 3: 0, 6: 10, 7: 12, 10: 0, 11: 12, 14: 7, 15: 10}, ('harpsoft', 1, (0, 3, 2, 3)), ('bellleft', 4, (4, 3)), 'k..k..g.c..g.k..', 't.hht.hot.hht.hh'),
 feast=('brass', 'strum', (4, 6, 12, 14), 'bass', {0: 0, 3: 0, 6: 7, 8: 0, 11: 0, 14: 7}, ('harp', 1, (0, 2, 3, 4)), ('bellleft', 4, (3, 5, 4, 5)), 'k..k..k.c..k..kg', 't.hot.hht.hot.hh'))
FAR = dict(lead='leadfar', flute='flutefar', choirlead='choirfar', brass='brassfar', belllead='bellfar', guitarlead='guitarfar'); SCENES = (0, 12, 26, 40, 55, 69, 84); CRASH = (4, 8, 12, 20, 26, 31, 40, 48, 55, 61, 69, 77, 83)
def bars():
    """for every bar, a list for each voice of (tick, note, who); note None lets the voice go"""
    B = read(); R = []; tail = []; assert len(B) == SCENES[-1], len(B)
    for b, (head, tune) in enumerate(B):
        ch, style = head; root, third = CH[ch]; lead, chord, struck, bass, pat, one, two, drums, brush = Z[style]; assert len(tune) == 16, (b, tune); V = [[] for _ in range(VOICES)]
        for s, t in enumerate(tune):
            if t == '-': V[0].append((s*STEP, None, lead))
            elif t != '.': V[0].append((s*STEP, note(t)-12*(lead == 'guitarlead'), lead))
        echo = tail+[(k+3*STEP, n, FAR[w]) for k, n, w in V[0]]; V[1] = [q for q in echo if q[0] < BAR]; tail = [(k-BAR, n, w) for k, n, w in echo if k >= BAR]
        low = root+36-(12 if root > 6 else 0)+(12 if bass == 'sub' else 0); V[2] = [(s*STEP, low+v-(12 if bass == 'sub' and low+v > 47 else 0), bass) for s, v in pat.items()]
        h = root+60-(12 if root > 4 else 0); three = sorted((h+(12 if h < 54 else 0), h+third, h+7)); mine, other = (3, 6) if b % 2 == 0 else (6, 3)
        for i in range(3):
            if not struck: V[mine+i] = [(0, three[i], f'{chord}{i}')]; V[other+i] = [(0, None, 'lead')]      # two sets of three take turns, so that one fades under the other
            else: V[3+i] = [(s*STEP, three[i], f'{chord}{i}') for s in struck]; V[6+i] = [(0, None, 'lead')]
        T = [0, third, 7, 12, 12+third, 19]; a = root+72-(12 if root > 4 else 0)
        for v, q in ((9, one), (10, two)):
            if q and isinstance(q[1], int): V[v] = [(s*STEP, a+T[q[2][s//q[1] % len(q[2])]], q[0]) for s in range(0, 16, q[1])]
            elif q and not struck:
                for i in range(3): V[other+i] = [(0, None, 'lead')]+[(s*STEP, three[i], f'{q[0]}{i}') for s in q[1]]
        V[11] = [(s*STEP, 69, dict(h='hat', t='tick', o='open')[c]) for s, c in enumerate(brush) if c != '.']
        if b in CRASH: V[12] = [(0, 69, 'crash')]
        if b+1 in SCENES[1:-1] or b == 47: V[12] = [(BAR-94, 69, 'sweep')]
        V[13] = [(s*STEP, {'d': 69+(s % 3)*-2, 'e': 67}.get(c, 69), dict(k='kick', d='drum', e='drumsoft')[c]) for s, c in enumerate(drums) if c in 'kde']; V[14] = [(s*STEP, 69, dict(s='snare', c='clap', g='ghost')[c]) for s, c in enumerate(drums) if c in 'scg']
        if style in ('last', 'hold'):
            for i in (0, 2, mine, mine+1, mine+2): V[i].append((94, None, 'lead'))
            V[9] = [q for q in V[9] if q[0] < 80]; V[10] = [q for q in V[10] if q[0] < 80]
        R.append(V)
    return R
def build():
    S = sounds(); ins = list(I); B = bars(); keys = {}; pats = {}; song = bytearray(); lists = [[] for _ in range(VOICES)]
    for V in B:
        for v in range(VOICES):
            o = bytearray(); at = 0
            for k, n, who in sorted(V[v], key=lambda e: e[0]): key = 0 if n is None else keys.setdefault((I[who][0], n), len(keys)+1); o += bytes((k-at, key, ins.index(who))); at = k
            o.append(255); o = bytes(o)
            if o not in pats: pats[o] = len(song); song += o
            lists[v].append(pats[o])
    assert len(keys) < 255; at = 0x1010; where = {}; ram = b''
    for n, (b, *_) in S.items(): where[n] = at+len(ram); ram += b
    assert at+len(ram) < 0x80000-0xade0, 'the sounds meet the hall'; pitch = [0]
    for (src, n) in keys: _, base, rate = S[src]; p = round(4096*rate/44100*2**((n-base)/12)); assert p < 0x4000, (src, n); pitch.append(p)
    data.put('waves', ram); data.put('song', bytes(song)); data.put('pitches', np.array(pitch, '<u2').tobytes()); data.put('orders', np.array(lists, '<u2').tobytes()); data.put('players', b''.join(np.array((where[w]//8, *e, l*82, r*82, h, t, 0), '<u2').tobytes() for w, e, l, r, h, t in I.values()))
    open('build/song.h', 'w').write(f'/* made by gen/song.py */\n#define BARS {len(B)}\n#define BAR {BAR}\n#define VOICES {VOICES}\nstatic const uint8_t scene_at[] = {{{", ".join(map(str, SCENES))}}};\n'); print('sound: waves', len(ram)//1024, 'KB, song', len(song), 'bytes,', len(keys), 'notes')
