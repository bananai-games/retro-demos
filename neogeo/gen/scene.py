"""The six scenes: for each picture which figures, where and how small, which colours change, which
words are written. Bars of 112 pictures; the song in assets/song.txt has the same ones."""
from stage import *
from stage import CAST_, FRIENDS_, THINGS_
rng = np.random.default_rng(5); TAU = math.tau
hop = lambda t, n=28: abs(math.sin(t*math.pi/n)); beat = lambda t, d=6: math.exp(-(t % 28)/d)
def key(t, L):      # between (moment, value) and the next, softly
    if t <= L[0][0]: return L[0][1]
    for (a, p), (b, q) in zip(L, L[1:]):
        if t < b: return mix(p, q, ease((t-a)/(b-a)))
    return L[-1][1]
def street(f, t, danger):      # the squares run: fifteen colours turn
    first, n, _ = AT['floor']; k = int(math.floor(t*15/(62/1.7*1.2/2))) % 15; q = round(danger*4)/4; rows = []
    for y in range(n):
        fog = clamp((y+.3)/2.4); a = np.array(mixc((24, 200, 255), (255, 60, 60), q)); b = np.array(mixc((44, 12, 96), (60, 0, 30), q)); far = np.array(mixc((150, 24, 130), (230, 40, 70), q)); r = [0]
        for i in range(15): p = (i+k) % 15; c = a*(.55+.45*math.sin(p/7*math.pi)) if p < 7 else b; r.append(tiles.word(far*(1-fog)+c*fog))
        rows.append(r)
    palette(f, first, rows, True)
def dive(a, b):      # the open sea and who lives in it, then down along the city
    S = Set(a, 'd', (0, 0, 0)); city = S.add('city'); K = ('jelly', 'block', 'sign'); mid = [[S.add(f'tower-{K[i % 3]}-'+('top' if j == 0 else 'body'), i & 1) for j in range(4)] for i in range(5)]
    fish = [(S.add(n+'0', i & 1), S.add(n+'1', i & 1), i) for i, n in enumerate(CAST_)]; near = [[S.add(f'tower-{K[(i+1) % 3]}-'+('top' if j == 0 else 'body'), i) for j in range(4)] for i in range(2)]; axo = [S.add('dive0'), S.add('dive1')]; bubbles(S, a, b, 9, 3, 2.2); D = 4*BAR-60
    for f in range(a+2, b):
        t = f-a; u = max(0, t-D)/(b-a-D); go = 1700*(u*.72+.28*u*u); F[f]['sky'] = sky(blend(BLACK, blend(SURFACE, DEEP, round(clamp(t/(b-a)*1.25)*24)/24), clamp((t//4)/9))); draw(f, city, 0, mix(262, 5, ease(u))-6*math.sin(t*.02), 1)
        for i, col in enumerate(mid):
            s = .6; top = 300+(0, 120, 40, 170, 70)[i]-go*.6; h = shown(int(s*4096)//16-1, 240)
            for j, o in enumerate(col):
                y = round(top)+j*h
                if j and y < -h: y += 3*h*math.ceil((-h-y)/(3*h))      # what has gone by comes back below
                if y < 224: draw(f, o, 6+i*63+(0, 3, -3, 4, 0)[i], y, s)
        for p, q, i in fish:      # two crossings each, the second among the towers
            for k, late in enumerate((40+i*44, 5*BAR+i*70)):
                v = t-late; way = 1 if (i+k) & 1 else -1; x = 160-way*200+way*v*(1.5+.13*(i % 4)); s = (.62, .78, .92, 1)[i*3 % 4]
                if v > 0 and -40 < x < 360: middle(f, (p, q)[(t//10+i) & 1], x, 40+(i*67+k*31) % 140+9*math.sin(t*.05+i*2), s, s*(1-.07*beat(t)))
        for i, col in enumerate(near):
            top = 420+i*170-go*1.35
            for j, o in enumerate(col):
                y = round(top)+j*240
                if y < -240 and j: y += 720*math.ceil((-240-y)/720)
                if -240 < y < 224: draw(f, o, -34 if i == 0 else 258, y, 1)
        turn = 0
        for m in (4*BAR, 8*BAR, 11*BAR): turn += clamp((t-m)/28)
        s = math.cos(turn*TAU); inn = ease(clamp((t-70)/70)); x = 160+(58-30*u)*math.sin(t*.026); y = mix(-60, 100, inn)+16*math.sin(t*.047); middle(f, axo[(f//7) & 1], x, y, max(.08, abs(s)), 1-.10*beat(t, 7))
    S.fade(a+8, [k/8 for k in range(9)], 4); at = lambda bar: a+int(bar*BAR)
    say(at(1), at(2)-8, 'BANANAI PRESENTS'); say(at(2), at(3)-8, 'A NEO GEO OF 1990'); say(at(5), at(6)-8, '380 SPRITES'); say(at(6), at(7)-8, 'NO BACKGROUND'); say(at(8), at(9)-8, 'NOT EVEN THE CITY')
def road(a, b):      # forwards, behind the axolotl: what comes later is farther and must be behind
    S = Set(a, 'r'); fl = S.add('floor'); K = ('block', 'sign', 'jelly'); D = 1.7; EV = 62; N = 16; pairs = [None]*N; crowd_ = [None]*14
    for i in reversed(range(N)): pairs[i] = S.add(f'tower-{K[i % 3]}-top', 0), S.add(f'tower-{K[(i+1) % 3]}-top', 1)
    for i in reversed(range(14)): crowd_[i] = S.add(CAST_[i*3 % 8]+'01'[i & 1])
    axo = [S.add('back0'), S.add('back1')]; bubbles(S, a, b, 6, 2, 1.0, 3); shake = 0
    lane = lambda i: (-46, 40, 0, 52, -30, 18, -56)[i % 7]
    for f in range(a+2, b):
        t = f-a; hor = 112+4*math.sin(t*.05); bend = 34*math.sin(t*.017); street(f, -t, 0); F[f]['sky'] = sky(NIGHT); draw(f, fl, 0, hor-3, 1); put = lambda s, x: 160+x*s+bend*(s-.4)
        for i, (l, r) in enumerate(pairs):
            zz = 1+D*(i+.2-t/EV)
            if zz < 1 or zz > 7: continue
            s = 1/zz; y = hor+110*s-240*s; draw(f, l, put(s, -130)-96*s, y, s); draw(f, r, put(s, 130), y, s)
        me = 0
        for i, o in enumerate(crowd_):
            zz = 1+D*(i*.8+1.6-t/EV*.92)
            if zz < 1 or zz > 7: continue
            s = 1/zz; middle(f, o, put(s, lane(i)*1.5), hor+110*s-32*s*1.5-14*s*hop(t+i*9, 14), min(1, s*1.5))
        n = (t/EV*.92-1.6)/.8; i0 = math.floor(n); dodge = lambda i: -math.copysign(46, lane(i)) if i >= 0 else 0; me = mix(dodge(i0), dodge(i0+1), ease(clamp((n-i0)*1.4)))
        inn = ease(clamp((t-4)/36)); middle(f, axo[(t//7) & 1], 160+me, mix(260, hor+72, inn)-9*hop(t), 1, 1-.12*beat(t))
    say(a+BAR, a+2*BAR-8, 'RUSH HOUR', 4); say(a+3*BAR, a+4*BAR-8, 'THE ROAD IS SPRITES', 4); say(a+5*BAR, a+6*BAR-8, 'SO IS THE TRAFFIC', 4); thin(a, b)
def chase(a, b):
    S = Set(a, 'c'); fl = S.add('floor'); K = ('block', 'sign', 'jelly'); D = 1.7; EV = 62; N = 15; most = (b-a)/28-2
    pairs = [(S.add(f'tower-{K[i % 3]}-top', 0), S.add(f'tower-{K[(i+1) % 3]}-top', 1)) for i in range(N)]; G = [[S.add(f'giant-{p}^{q}') for q in 'tb'] for p in ('shut', 'open')]; H = [S.add('far-shut'), S.add('far-open')]; axo = [S.add('run0'), S.add('run1')]; bubbles(S, a, b, 4, 1, 1.0, 3)
    for f in range(a+2, b):
        t = f-a; hor = 128+3*math.sin(t*.05); danger = clamp((t-224)/160); street(f, t, danger); F[f]['sky'] = sky(blend(NIGHT, FEAR, round(danger*12)/12)); draw(f, fl, 0, hor-3, 1)
        step = t//28+ease(clamp((t % 28)/9)); gs = min(1, .05*(1.0/.05)**(clamp(step/most)**.9))
        for i, (l, r) in enumerate(pairs):
            zz = 1+D*((t+3.5*EV)/EV-i)
            if zz < 1 or zz > 7: continue
            s = 1/zz; y = hor+110*s-240*s
            if (130+96)*s < 200*gs*.9: continue
            draw(f, l, 160-130*s-96*s, y, s); draw(f, r, 160+130*s, y, s)
        shut = (t % 28) > 13; gx, gy = 160+22*math.sin(t*.045)*(1-gs*.6), hor-8+20*gs+5*math.sin(t*.11)
        if gs <= .5: middle(f, H[0 if shut else 1], gx, gy, gs*2)
        else: giant(f, G[0 if shut else 1], gx, gy, gs)
        inn = ease(clamp((t-4)/40)); middle(f, axo[(t//6) & 1], 160+52*math.sin(t*.043+2.2), mix(-60, hor+44, inn)+8*abs(math.sin(t*.11)), 1, 1-.12*beat(t))
    say(a+20, a+108, 'SOMETHING IS HUNGRY', 4); thin(a, b)
def jaws(a, b):
    S = Set(a, 'j'); G = [S.add('giant-gape^'+q) for q in 'tb']; back = S.add('flee0'), S.add('flee1'); up, low = S.add('jaw-up'), S.add('jaw-low'); front = S.add('flee0'), S.add('flee1'); bubbles(S, a, b, 5, 4, 3, 8)
    for f in range(a+2, b):
        t = f-a; F[f]['sky'] = sky(blend(FEAR, BLACK, .5)); near = clamp((t-28)/56)**2; hit = t-84; sh = 0 if hit < 0 else 7*math.exp(-hit/6)*math.cos(hit*2.1)
        giant(f, G, 160+rng.integers(-2, 3), mix(118, 38, ease(clamp(t/40)))+rng.integers(-2, 3)+sh, 1); gap = mix(118, 4, near) if hit < 0 else abs(sh)*.6
        draw(f, up, 0, -18-gap+sh*.3, 1); draw(f, low, 0, 112-30+gap+sh*.3, 1)
        s = mix(.18, .40, clamp(t/60)) if t < 60 else mix(.40, 1, ease(clamp((t-60)/22))); y = mix(196, 122, ease(clamp(t/44))) if t < 76 else 122-(t-76)**1.6*1.3; o = (back if t < 70 else front)[(t//4) & 1]
        if y > -100: middle(f, o, 160+10*math.sin(t*.4), y, s)
def throat(a, b):      # rings of ten balls: ring k keeps its strips and its place, a step on it is ring k-1
    S = Set(a, 't', (0, 0, 0)); first, n, _ = AT['gum'][0], len(ROWS['gum']), 0; size = [96, 96, 96, 64, 48, 32, 32, 16]; RAD = 196; Q = .72; M = 9
    ring = [None]*8
    for k in reversed(range(8)): ring[k] = [S.add(f'gum{size[k]}', 0, k*n) for _ in range(M)]
    junk = [S.add('t-'+x) for x in reversed(THINGS_[:7])][::-1]; axo = [S.add('back0'), S.add('back1')]; flee = [S.add('flee0'), S.add('flee1')]; out = b-2*BAR; way = 0.; bubbles(S, a, b, 6, 2, 2.0, 9)
    for f in range(a+2, b):
        t = f-a; back = f >= out; v = mix(.030, .046, clamp(t/600))*(1+.5*beat(t, 8)) if not back else -mix(.02, .16, clamp((f-out)/130)); way += v; whole = math.floor(way); ph = way-whole; warm = round(clamp((t-8*BAR)/(2*BAR))*8)/8
        cx = lambda s: 160+80*math.sin(t*.021)*(1-s)**2; cy = lambda s: 112+44*math.sin(t*.027+1)*(1-s)**2; squeeze = 1+.10*beat(t, 7)
        for k in range(8):
            r = RAD*Q**(k-ph); d = r/RAD; q = min(1, r*.74/size[k])
            for j, o in enumerate(ring[k]):
                g = TAU*(j+.5*((k+whole) & 1))/M+t*.004+(k-ph)*.12; x, y = cx(d)+r*math.cos(g)*1.12, cy(d)+r*.92*math.sin(g)*squeeze; h = size[k]*q/2
                if -h < x < 320+h and -h < y < 224+h: middle(f, o, x, y, q)
        rows = []
        for k in range(8):      # a ring takes light as it comes
            L = clamp(Q**(k-round(ph*8)/8)*1.35+.06*round(beat(t, 7)*4)/4); tone = lambda c: [c[0]]+[mixw(dim(w, L), tiles.word((255*L, 90*L, 40*L)), warm*.45) for w in c[1:]]; rows += [tone(c) for c in ROWS['gum']]
        if t > 6 and t % 2 == 0: palette(f, first, rows, True)
        F[f]['sky'] = sky([(0, (24, 0, 30)), (.5, mixc((60, 4, 50), (150, 40, 10), warm)), (1, (24, 0, 30))])
        for i, o in enumerate(junk):
            z = (way*.62-i*.9) % 6.3; s = Q**(6.3-z)*2.1; g = i*2.3+t*.012; r = 78*s*.8
            if t > 60 and .06 < s < 2: middle(f, o, cx(s/2)+r*math.cos(g), cy(s/2)+r*.8*math.sin(g), min(1, s)*max(.12, abs(math.cos(t*.03+i))), min(1, s))
        if not back: s = mix(1, .8, ease(clamp(t/90))); middle(f, axo[(t//7) & 1], 160+44*math.sin(t*.031), mix(-50, 128, ease(clamp((t-6)/50)))+22*math.sin(t*.043), s, s*(1-.12*beat(t)))
        else: s = clamp(mix(.3, 1, ease(clamp((f-out)/150)))); middle(f, flee[(t//4) & 1], 160+30*math.sin(t*.09), 112+16*math.sin(t*.13), s)
    thin(a, b, 'gum')
    at = lambda bar: a+int(bar*BAR); say(at(1), at(2)-8, 'SWALLOWED WHOLE'); say(at(3), at(4)-8, 'IT EATS ANYTHING'); say(at(8), at(9)-8, 'TICKLE TICKLE'); say(at(10), at(11)-8, 'AH...  AH...'); say(at(11), b-1, 'ATCHOO!')
    for k in range(12): F[b-12+k]['sky'] = sky([(0, mixc((60, 4, 50), (255, 255, 255), k/11)), (1, mixc((60, 4, 50), (255, 255, 255), k/11))])
    for k in range(4): palette(b-8+k*2, first, [[r[0]]+[mixw(w, 0x7fff, (k+1)/4) for w in r[1:]] for r in rows])
def fight(a, b):      # moments in beats, 28 pictures each
    S = Set(a, 'f'); arena = S.add('arena'); K = {n: S.add('king-'+n) for n in ('a', 'b', 'up', 'sad')}; bub = S.add('great'); A = {n: S.add('f-'+n) for n in ('stand', 'walk1', 'walk2', 'jump', 'blow', 'hurt', 'fall')}; shot = [S.add('bubble-big') for _ in range(4)]; cup = S.add('cup'); spark = [S.add('spark') for _ in range(4)]
    words_ = [('ROUND1', 1, 4.4, 62), ('FIGHT', 5, 7.6, 62), ('KO', 56, 60, 62)]; L = [[S.add('letter-'+c) for c in w] for w, *_ in words_]; bubbles(S, a, b, 5, 2, .8, 21)
    AX = [(0, 60), (3, 112), (8, 112), (11, 160), (12.4, 160), (14, 116), (22, 124), (26, 124), (28, 58), (31, 58), (33, 96), (34, 96), (36, 44), (39, 60), (40, 60), (42, 130), (44, 110), (48, 120), (56, 120), (58, 176)]
    AY = [(0, 0), (12.3, 0), (13.1, 84), (14, 0), (26, 0), (27, 70), (28, 0), (34, 0), (35, 90), (36, 0), (40, 0), (41, 100), (43, 106), (44, 0)]
    KX = [(0, 390), (3, 338), (8, 338), (11, 290), (13, 262), (15, 318), (24, 330), (26, 206), (29, 322), (32, 322), (34, 176), (37, 312), (48, 326), (49, 326), (55, 306), (64, 300)]; KY = [(49.2, 0), (54, 86), (55, 92), (55.8, 0), (56.2, 16), (56.6, 0)]
    shots = [16, 17, 18, 20, 21, 22, 41, 42, 43]; hits = [(26, 'a', .42), (34, 'a', .36), (13.1, '-', 0)]+[(s+.9, 'k', .055) for s in shots]+[(55.8, 'k', 1)]
    first, n, _ = AT['king']; last = {}
    for s in shots+[55.8]: S.glow(a+round((s+(.9 if s != 55.8 else 0))*28), 'king', (.8, .5, .2, 0))
    for f in range(a+2, b):
        t = f-a; q = t/28; ax, ay, kx, ky = key(q, AX), key(q, AY), key(q, KX), key(q, KY); shake = 0
        for h, _, _ in hits:
            if 0 <= q-h < .8: shake += (7 if h in (26, 34, 13.1, 55.8) else 2)*math.exp(-(q-h)*6)*math.cos(q*70)
        gap = abs(kx-ax); z = clamp(320/(gap+215), .74, 1); z = mix(.74, z, ease(clamp((q-1)/6))); half_ = 160/z; c = clamp((ax+kx)/2, half_, 448-half_); X = lambda x: 160+(x-c)*z; ground = 224-22*z+shake; Y = lambda y: ground-y*z
        F[f]['sky'] = sky(blend(STAGE, FEAR, round(clamp(beat(t, 9)*.5 if q > 56 else 0)*8)/8)); draw(f, arena, X(0), 224-240*z+shake*.6, z)
        pose = 'up' if any(0 <= q-h < w for h, w in ((3, 1), (7, 1), (12.2, 1.2), (25, 1.3), (33, 1.3), (36.5, .5), (37.5, .5), (38.5, .5))) else 'sad' if 49 <= q else 'ab'[(t//(7 if gap > 0 and 8 < q < 49 else 14)) & 1]; push = sum(9*math.exp(-(q-h)*5) for h, w, _ in hits if w == 'k' and 0 <= q-h < 1); sq = 1-.05*beat(t); low = .5 if 55.7 < q < 56 else .9 if q > 56 else 1
        o = K[pose]; draw(f, o, X(kx+push)-120*z, Y(ky)-(240*sq*low-14)*z, z, z*sq*low)
        if 44.2 < q < 55:
            s = .15+.35*ease(clamp((q-44.2)/3)) if q < 48 else mix(.5, 1, ease(clamp((q-48)/1))); bx = mix(ax+66, kx, ease(clamp((q-47.6)/1.3))); by = mix(52, 92, ease(clamp((q-47.6)/1.3)))+ky; w = 1+.05*math.sin(t*.3); middle(f, bub, X(bx), Y(by), min(1, s*w), min(1, s*(2-w)))
        blow = any(-.25 < q-s < .35 for s in shots) or 44 < q < 48; me = 'hurt' if 26 <= q < 28.6 or 34 <= q < 37 else 'blow' if blow else 'jump' if ay > 4 or q > 56 and hop(t) > .35 else 'walk'+'12'[(t//7) & 1] if 8 < q < 11 or q < 3 or 31 < q < 33 or 56 <= q < 58 else 'stand'
        up = ay+(22*hop(t) if q > 48.5 else 0); s1 = 1-.05*beat(t); draw(f, A[me], X(ax)-72*z, Y(up)-(144*s1-8)*z, z, z*s1)
        if q > 58: middle(f, cup, X(ax), Y(up+138+max(0, 60*(58.6-q))), z)
        for i, s in enumerate(shots):
            v = (q-s)/.9; y0 = key(s, AY)+58
            if 0 <= v < 1: middle(f, shot[i % 4], mix(X(ax+52), X(kx-46), v), Y(mix(y0, 78, v)+10*math.sin(v*9)), z*min(1, .4+v*2))
        for i, (h, w, _) in enumerate(hits):
            v = (q-h)*2.6
            if 0 <= v < 1: middle(f, spark[i % 4], X((kx-50) if w == 'k' else (ax+30)), Y(76+(ay if w == 'a' else 0)), z*min(1, .35+v*1.4)*abs(math.cos(v*5)), z*min(1, .35+v*1.4))
        for (w, t0, t1, y), row in zip(words_, L):
            for i, o in enumerate(row):
                v = q-t0-i*(.25 if w != 'KO' else .5); gapx = 50 if w != 'KO' else 74
                if v < 0 or q > t1+.4: continue
                k = clamp(v/.5); sx = abs(math.cos((1-ease(k))*math.pi*2)); x = 160+(i-(len(w)-1)/2)*gapx+(0 if w != 'ROUND1' else (10 if i == 5 else -6)); middle(f, o, x, y+20-60*(1-ease(k)), max(.06, sx*(1-clamp((q-t1)/.4))), 1 if k < 1 else 1-.08*beat(t))
        full = [1-sum(h[2] for h in hits if h[1] == w and q >= h[0]) for w in 'ak']
        for side, e in enumerate(full):
            m = round(clamp(e)*14)
            if last.get(side) != m and t > 10: last[side] = m; F[f]['loose'] = False; F[f]['fix'] += [(0x7000+((24 if side else 2)+i)*32+3, 1 << 12 | GLYPH['empty' if not (i < m if side else i >= 14-m) else 'low' if m < 5 else 'full']) for i in range(14)]
        n_ = '%02d' % max(0, 99-int(q*1.5))
        if t > 10 and last.get('n') != n_ and q < 56: last['n'] = n_; small(f, n_, 18, 3)
    small(a+12, 'AXO', 2, 5); small(a+12, 'CRAB', 30, 5); say(a+58*28, b-6, 'AXO WINS', 24)
    F[b-4]['loose'] = False; F[b-4]['fix'] += [(0x7000+c*32+r, 0) for c in range(1, 39) for r in range(3, 7)]
HUES = dict(sphere=(255, 90, 190), cube=(80, 200, 255), ring=(255, 190, 60), helix=(90, 255, 160), wave=(110, 130, 255), heart=(255, 60, 90), axo=(255, 120, 200), galaxy=(190, 120, 255))
def cloud(a, b):      # 240 bubbles the 68000 turns by itself: here only which shape and how it is turned
    S = Set(a, 'b'); first = AT['ball'][0]; far = [S.add(n+'0', i & 1) for i, n in enumerate(CAST_[:6])]; balls = [S.add('ball', 0, k//30) for k in range(240)]; axo = [S.add('ride0'), S.add('ride1')]; bubbles(S, a, b, 6, 2, .8, 31); import shapes
    seq = ['sphere', 'sphere', 'cube', 'cube', 'ring', 'ring', 'helix', 'helix', 'wave', 'galaxy', 'heart', 'heart', 'axo', 'axo']; assert len(seq)*BAR == b-a; ay = ax = 0.; assert balls[0][0] == LIVE, balls[0]
    for f in range(a+2, b):
        t = f-a; n = t//BAR; s = seq[n]; was = seq[n-1] if n else s; u = clamp((t % BAR)/24); hue = np.array(mixc(HUES[was], HUES[s], round(u*8)/8)); flat = s in ('heart', 'axo'); k = beat(t, 8)
        if flat: ay = mix(ay, TAU*round(ay/TAU)+.55*math.sin(t*.045), .06); ax = mix(ax, .15*math.sin(t*.03), .06)
        else: ay += .028; ax = .45*math.sin(t*.013)+(.25 if s in ('ring', 'galaxy', 'wave') else 0)
        size = (1.0+.10*k)*mix(1.25, 1, ease(clamp(t/60)))*(1 if t < b-a-24 else 1+((t-(b-a-24))/10)**2)
        F[f]['cloud'] = shapes.NAMES.index(s), int(ay/TAU*256) & 255, int(ax/TAU*256) & 255, 0, round(160+18*math.sin(t*.019)), round(110+8*math.sin(t*.031)), min(1000, int(size*256))
        if t > 5 and t % 4 == 0:
            rows = []
            for g in range(8):
                L = ((.78+.30*g/7) if flat else (.42+.68*g/7))*(1+.18*round(k*4)/4); rows.append([0]+[tiles.word(np.clip(hue*L*(.35+.75*i/13)+60*L*max(0, i-8)/5, 0, 255)) for i in range(14)]+[tiles.word((255*min(1, L+.2),)*3)])
            palette(f, first, rows, True)
        F[f]['sky'] = sky([(0, (4, 4, 30)), (.45, tuple(hue*.10+np.array((8, 6, 40)))), (1, tuple(hue*.38))])
        for i, o in enumerate(far): x = (i*83+t*(.5+.1*(i % 3))*(1 if i & 1 else -1)) % 400-40; middle(f, o, x, 34+(i*53) % 160+6*math.sin(t*.04+i), .42)
        q = t*.02; by = ease(clamp((t-10*BAR+30)/50)); middle(f, axo[(t//14) & 1], mix(160+142*math.cos(q), 284, by), mix(176+20*math.sin(q*2), 176, by)-8*hop(t), mix(max(.1, min(1, abs(math.sin(q)*3))), 1, by), 1-.08*beat(t))
    F[a]['cloud'] = F[a+1]['cloud'] = F[a+2]['cloud']; at = lambda bar: a+int(bar*BAR)
    say(at(.5), at(1.5), '240 BUBBLES', 26); say(at(2.5), at(3.7), 'TURNED IN 3D', 26); say(at(4.5), at(5.7), 'BY A 68000', 26); say(at(6.5), at(7.7), 'AT 12 MHZ', 26); say(at(10.5), at(11.7), 'WITH LOVE', 26)
def parade(a, b):
    S = Set(a, 'p'); city = S.add('city'); K = ('block', 'sign', 'jelly'); tow = [S.add(f'tower-{K[i % 3]}-top', i & 1) for i in range(5)]; deck = S.add('deck'); line = []; x = 0
    for n, w, s, lift in [('one', 62, 1, 0), ('two', 58, 1, 0), ('three', 58, 1, 0), ('four', 66, 1, 0)]+[(c, 60, 1, 16*(c in ('jelly', 'puffer', 'cuttle'))) for c in CAST_[:4]]+[('king-far', 156, 1, 0)]+[(c, 60, 1, 0) for c in CAST_[4:]]+[('kraken', 166, 1, 0), ('far-sad', 220, 1, 4)]:
        o = [S.add('far-sad')]*2 if n == 'far-sad' else [S.add(n+'0'), S.add(n+'1')]; line.append((n, o, x+w/2, lift)); x += w
    cup, crown = S.add('cup'), S.add('crown'); bubbles(S, a, b, 8, 3, 1.0, 41); v = (x+190)/(b-a-20)
    for f in range(a+2, b):
        t = f-a; F[f]['sky'] = sky(blend(DEEP, STAGE, round(clamp(t/(b-a))*24)/24)); draw(f, city, 0, 0, 1); dx = -(t*.8) % 32-32; draw(f, deck, dx, 176, 1)
        for i, o in enumerate(tow): draw(f, o, (i*100-t*.45) % 500-130, 176-240*.72, .72)
        for i, (n, o, at_, lift) in enumerate(line):
            px = -10-at_+t*v; w, h, _ = PICS[o[0][1]]; h *= 16
            if not -120 < px < 440: continue
            k = .78 if n == 'far-sad' else 1; h *= k; jump = (15 if h < 100 else 7)*hop(t+i*7); s = 1-.08*beat(t+i*7); y = 188-lift*(1+.4*math.sin(t*.08+i))-jump; draw(f, o[(t//9+i) & 1], px-w*8*k, y-h*s, k, s*k)
            if n == 'one': middle(f, cup, px+2, y-h-24, 1)
            if n == 'far-sad': middle(f, crown, px+26, y-h+16, .8)
    at = lambda bar: a+int(bar*BAR); say(at(.3), at(1.6), 'THE FRIENDS', 3); say(at(2), at(3.4), 'THE NEIGHBOURS', 3); say(at(3.6), at(4.8), 'CODE PICTURES MUSIC', 3); say(at(5), at(6.1), 'MADE WITH CLAUDE', 3); say(at(6.3), b-6, 'NO HARD FEELINGS', 3)
def logo(a, b):
    S = Set(a, 'l'); city = S.add('city'); sad = S.add('far-sad'); axo = [S.add('ride0'), S.add('ride1')]; L = [(S.add('letter-'+c), x, y, i) for i, (c, x, y) in enumerate((('A', 52, 54), ('X', 112, 54), ('O', 172, 54), ('N', 70, 134), ('E', 130, 134), ('O', 190, 134), ('N', 250, 134)))]; bubbles(S, a, b, 10, 4, 1.2, 12)
    for f in range(a+2, b):
        t = f-a; F[f]['sky'] = sky(STAGE); draw(f, city, 0, mix(150, 96, ease(clamp(t/120))), 1)
        for o, x, y, i in L:      # each turns like a card as it comes
            q = t-6-i*14
            if q < 0: continue
            k = clamp(q/34); turn = math.cos((1-ease(k))*math.pi*3); wave = 0 if t < 150 else 5*math.sin((t-150)*.09-i*.6)*clamp((t-150)/20); middle(f, o, x, y-90*(1-ease(k))**2+wave, max(.07, abs(turn)))
        y = key(t, [(230, 330), (270, 206), (330, 210), (430, 206), (470, 330)])
        if y < 320: middle(f, sad, 160+6*math.sin(t*.05), y+3*hop(t), 1)
        q = ease(clamp((t-96)/30)); middle(f, axo[(t//14) & 1], mix(380, 256, q), 58-8*hop(t), 1, 1-.08*beat(t, 5))
    for t0 in (112, 140, 224, 336, 448, 560): S.glow(a+t0, 'letter', [1-k/7 for k in range(8)])
    line = 'BANANAI.GAMES'
    for t0 in (130, 186): say(a+t0, a+t0+42, line, 27)
    say(a+276, a+440, 'STILL HUNGRY', 27); text(a+476, line, 27); S.fade(b-60, [1-(k+1)/8 for k in range(8)], 4)
    for k in range(60): F[b-60+k]['sky'] = sky(blend(STAGE, BLACK, clamp((k//4+1)/8)))
    wipe(b-20, line, 27)
LIVE = 25; at = [k*BAR for k in (0, 12, 19, 25, 26, 38, 54, 68, 76, 82)]; assert at[-1] == LAST
for make, x, y in zip((dive, road, chase, jaws, throat, fight, cloud, parade, logo), at, at[1:]): make(x, y)
for s in SCENES: assert not any(F[s.start+k]['pal'] or F[s.start+k]['fix'] for k in range(1, 6) if not F[s.start+k]['loose']), s.start      # the drawings are being laid: these pictures may be skipped
