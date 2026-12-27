"""assets/song.txt -> what the two sound chips are told, frame by frame.
Three square waves and a noise on every console; the FM chip of the Japanese
one adds a deep bass, a chord, the lead again and drums."""
import re, sys, struct
N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def midi(s): return N[s[:-1]]+12*(int(s[-1])+1)
CH = {}
for root, kinds in dict(C='M m7', D='M m', E='m', F='M m7', G='M m', A='M m m7').items():
    for k in kinds.split(): CH[root+{'M': ''}.get(k, k)] = [(N[root]+i) % 12 for i in {'M': (0, 4, 7), 'm': (0, 3, 7), 'm7': (0, 3, 7, 10)}[k]]
CH['Bb'] = [10, 2, 5]; CH['Ab'] = [8, 0, 3]
T = 7
def read(path='assets/song.txt'):
    bars = []
    for l in open(path):
        l = l.strip()
        if l.startswith('part'):
            h, c = l.split(':'); _, sc, style, ins = h.split(); new = [dict(scene=int(sc), style=style, ins=0 if ins == '-' else int(ins), chord=x, lead=None) for x in c.split()]; bars += new
        elif l.startswith('lead'):
            for b, x in zip(new, l[5:].split('|')):
                b['lead'] = x.split(); assert len(b['lead']) == 16, l
    return bars
def near(pc, lo): return lo+(pc-lo) % 12
# style: bass steps (o = the octave), kicks, snares, hats, arpeggio
BASS = dict(pad='', light='x.......x.....x.', full='x..x..x.x..x..o.', drive='x.o.x.o.x.o.x.o.', motor='xxoxxxoxxxoxxxox', float='x.........x.....', funk='x..x..o..xx.o.x.', bounce='x...o...x...o.x.', last='x...............')
KICK = dict(pad='', light='x.......x.......', full='x...x...x...x...', drive='x...x...x...x.x.', motor='x...x...x...x...', float='x.........x.....', funk='x..x......x..x..', bounce='x.......x.......', last='x...............')
SNARE = dict(light='', full='....x.......x...', drive='....x.......x..x', motor='....x.......x...', float='........x.......', funk='....x.......x..x', bounce='....x.......x.x.')
HAT = dict(light='..x...x...x...x.', full='..x...x...x...x.', drive='..x...x...x...x.', motor='x.xxx.xxx.xxx.xx', float='....x.......x...', funk='x.xxx.xxx.xxx.xx', bounce='..x...x...x...x.')
def on(t, style, s): p = t.get(style, ''); return p[s] if p and p[s] != '.' else ''
def arrange(bars):
    psg, fm = [], []; f0 = {'v': [15]*4, 'p': [0]*3, 'n': -1}
    past = [0]*6; key = {}; fv = {}
    bass = dict(p=0, e=99); lead = dict(m=0, e=99, l=0); kick = 99; ns = 99; nk = 0; arp = 99; am = 0
    def fnum(m):
        f = 440*2**((m-69)/12); b = 0
        while f*2**(19-b)/49716 > 511: b += 1
        return round(f*2**(19-b)/49716), b
    def play(q, ch, m, ins, vol):
        n, b = fnum(m); q += [(0x20+ch, 0), (0x30+ch, ins << 4 | vol), (0x10+ch, n & 255), (0x20+ch, 0x10 | b << 1 | n >> 8)]
    def off(q, ch): q.append((0x20+ch, 0))
    first = [(0x0E, 0x20), (0x16, 0x20), (0x17, 0x50), (0x18, 0xC0), (0x26, 5), (0x27, 5), (0x28, 1), (0x36, 0xF1), (0x37, 0x42), (0x38, 0x43)]
    for bi, b in enumerate(bars):
        st = b['style']; pcs = CH[b['chord']]; root = near(pcs[0], 45); notes = sorted(near(p, 67 if st != 'float' else 62) for p in pcs)
        ladder = notes+[n+12 for n in notes]; nxt = bars[bi+1] if bi+1 < len(bars) else None
        for s in range(16):
            for t in range(T):
                w = []; q = first if (bi, s, t) == (0, 0, 0) else []; q = list(q); fr = f0
                if t == 0:
                    d = 0x20; k = on(BASS, st, s)
                    if k:
                        m = root+(12 if k == 'o' else 0); bass = dict(p=m, e=0); play(q, 0, m-12, 13 if st not in ('light', 'float', 'bounce') else 14, 1)
                    if on(KICK, st, s): kick = 0; d |= 0x10
                    if on(SNARE, st, s): ns = 0; nk = 1; d |= 8
                    elif on(HAT, st, s): ns = 0; nk = 0; d |= 1
                    if s == 0 and bi % 4 == 0 and st not in ('pad', 'float'): d |= 2
                    # a fill at the end of eight bars
                    if bi % 8 == 7 and s >= 12 and st not in ('pad', 'last', 'float'): d |= 4 if s & 1 else 8; ns = 0; nk = 1
                    if d != 0x20: q += [(0x0E, 0x20), (0x0E, d)]
                    if s == 0:                                                   # the chord, held
                        pad = {'pad': (1, 5), 'light': (1, 6), 'full': (1, 6), 'drive': (8, 7), 'motor': (10, 8), 'float': (1, 4), 'funk': (8, 8), 'bounce': (8, 8), 'last': (1, 4)}[st]
                        for i, n in enumerate([near(p, 55) for p in pcs[-3:]]): play(q, 1+i, n, *pad)
                    # square 1: the arpeggio
                    pat = {'pad': [0, 1, 2, 3, 4, 3, 2, 1]*2, 'light': [0, 2, 1, 3, 2, 4, 3, 5]*2, 'full': [0, 1, 2, 3]*4, 'drive': [0, -1, 2, 1, -1, 2, 0, -1]*2, 'motor': [0, 2, 1, 2]*4,
                           'float': [0, -1, 1, -1, 2, -1, 3, -1, 4, -1, 3, -1, 2, -1, 1, -1], 'funk': [-1, -1, 0, -1, -1, 2, -1, 1, -1, -1, 0, -1, 2, -1, -1, 1], 'bounce': [-1, -1, 0, 2, -1, -1, 0, 2]*2, 'last': [0, 1, 2, 3, 4, 5]+[-1]*10}[st]
                    if pat[s] >= 0 and not (st == 'last' and bi == len(bars)-1): am = ladder[pat[s] % len(ladder)]; arp = 0
                    n = b['lead'][s] if b['lead'] else '.'
                    if n != '.':
                        m = midi(n); lead = dict(m=m, e=0, l=1); play(q, 4, m, b['ins'], 1 if st != 'float' else 0)
                    past.append(lead['m'] if n != '.' else 0); e = past[-4]
                    if e: play(q, 5, e, b['ins'] or 12, 7)
                    if not b['lead'] and s == 0 and bi: off(q, 4)
                # the squares' envelopes, a value a frame
                v = [15, 15, 15, 15]; p = [0, 0, 0]
                if bass['p']:
                    v[0] = min(15, 2+bass['e']//(4 if st != 'last' else 12)); p[0] = bass['p']; bass['e'] += 1
                per0 = None
                if kick < 4: per0 = 400+kick*170; v[0] = 1; kick += 1
                if arp < 60: v[1] = min(15, (5 if st in ('pad', 'light', 'float') else 6)+arp//(4 if st in ('pad', 'float', 'light') else 2)); p[1] = am; arp += 1
                if lead['l']:
                    e = lead['e']; v[2] = min(14, 1+(e//9)); p[2] = lead['m']; lead['e'] += 1
                    if v[2] >= 14: v[2] = 15
                if ns < 14: v[3] = min(15, (3+ns) if nk else 6+ns*3); ns += 1
                nn = 5 if nk else 4
                if fr['n'] != nn and v[3] < 15: w.append(0xE0 | nn); fr['n'] = nn
                for i in range(3):
                    if v[i] < 15:
                        per = per0 if i == 0 and per0 else 3579545/32/(440*2**((p[i]-69)/12))
                        if i == 2 and lead['e'] > 14: per += [0, .012*per/2, 0, -.012*per/2][(lead['e']//2) % 4]
                        per = max(1, min(1023, round(per)))
                        if per != fr['p'][i]: w += [0x80 | i << 5 | per & 15, per >> 4]; fr['p'][i] = per
                for i in range(4):
                    if v[i] != fr['v'][i]: w.append(0x90 | i << 5 | v[i]); fr['v'][i] = v[i]
                psg.append(w); fm.append(q)
    return psg, fm
def pack():
    """Frames of equal content are kept once: a table of where, and the pool."""
    bars = read(); psg, fm = arrange(bars); pool, at, where = bytearray(), {}, []
    for w, q in zip(psg, fm):
        b = bytes([len(w), *w, len(q)])+bytes(x for r in q for x in r)
        if b not in at: at[b] = len(pool); pool += b
        where.append(at[b])
    return bars, where, bytes(pool), psg, fm
if __name__ == '__main__':
    b, w, p, psg, fm = pack(); print(len(b), 'bars', len(w), 'frames', round(len(w)/59.92, 1), 's; pool', len(p), 'busiest FM frame', max(map(len, fm)), [i for i in range(1, 90) if b[i]['scene'] != b[i-1]['scene']])
