"""The figures and the city, rendered twice as large as wanted into build/raw/ (art/paint.py
finishes them). It reads Axo Neon's own models, beside this repository:

    blender -b --factory-startup --python art/render.py -- [the beginning of a name]"""
import os, sys, re
AXO = os.path.abspath('../../axo-neon/art').replace('\\', '/'); RAW = os.path.abspath('build/raw').replace('\\', '/'); only = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; sys.argv = sys.argv[:1]
os.environ['SBB_ART'] = AXO; src = open(AXO+'/sprites.py', encoding='utf-8').read()
exec(compile(src, 'sprites.py', 'exec'))
wide = {'wide': .2}
exec(compile(re.search(r'def boss\(pose\):.*?return k\n', src, re.S).group(0).replace("wide = .2 if pose == 'spit' else 0", "wide = GAPE.get(pose, 0)"), 'boss', 'exec'))
GAPE = {'spit': .2, 'gape': .5}
for o in [o for o in sc.collection.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
def lights(*L):
    for o in [o for o in sc.collection.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    for loc, e, s, c in L:
        l = bpy.data.lights.new('L', 'AREA'); l.energy = e; l.size = s; l.color = lin(c)[:3]; o = bpy.data.objects.new('L', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 1))-o.location).to_track_quat('-Z', 'Y').to_euler()
bg = next(x for x in sc.world.node_tree.nodes if x.type == 'BACKGROUND')
DAY = (((-4, -9, 9), 1300, 5, '#fff0ff'), ((8, -5, 4), 900, 5, '#5cc8ff'), ((-8, -3, 2), 700, 5, '#ff5cc0'), ((0, 8, 8), 900, 8, '#ffffff'))
DEEP = (((-3, -8, 12), 700, 4, '#c8b8ff'), ((9, -4, 1), 1500, 4, '#20c8ff'), ((-9, -4, 1), 1500, 4, '#ff30a0'))
def shot(name, make, w, h, span, mid, light=DAY, sky=('#a8b8ff', .6), tip=.1):
    """w x h points, `span` units across, looking at height `mid`."""
    if only and not name.startswith(only[0]): return
    lights(*light); bg.inputs[0].default_value = lin(sky[0]); bg.inputs[1].default_value = sky[1]
    k = make(); r.resolution_x, r.resolution_y = w*2, h*2; cd.ortho_scale = span*max(1, h/w); d = Vector((0, -1, tip)).normalized(); cam.location = Vector((0, 0, mid))+d*30; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cd.clip_end = 200
    r.filepath = f'{RAW}/{name}.png'; bpy.ops.render.render(write_still=True, scene=sc.name); k.drop()
def axo(pose, turn=30, tilt=None, lean=0, fright=False):
    k = axolotl(PINK, pose);
    if fright:      # brows up in the middle, a mouth that shouts
        C = (0, -.05, 1.22); S = (.78, .62, .6); k.brows(C, S, .32, C[2]+.4, .17, 26); q = k.surf(C, S, 0, C[2]-.24, 0); k.ell(q, (.2, .07, .2), '#8c1f45', .03); k.ell(q+Vector((0, -.05, -.09)), (.12, .04, .08), '#ff7f97', False)
    e = k.root.rotation_euler; k.root.rotation_euler = rad(lean, math.degrees(e[1]) if tilt is None else tilt, turn); return k
for i, p in enumerate(('jump', 'fall')):
    shot(f'dive{i}', lambda: axo(p, 24, 128), 128, 128, 4.6, 0)
    shot(f'flee{i}', lambda: axo(p, 0, (-9, 9)[i], -12, True), 192, 192, 3.6, 1.2)
    shot(f'ride{i}', lambda: axo(('jump', 'stand')[i]), 128, 128, 3.6, 1.2)
def giant(p): k = boss(p); k.root.rotation_euler = rad(0, 0, 0); return k
for n, p in (('shut', 'swim1'), ('open', 'spit'), ('gape', 'gape'), ('sad', 'sad')): shot('giant-'+n, lambda: giant(p), 448, 416, 3.24, 1.12, (((-3, -9, 9), 900, 5, '#ffe8c0'), ((8, -5, 1), 1200, 4, '#20c8ff'), ((-8, -5, 0), 1200, 4, '#ff30a0')), ('#7070ff', .35))
# --- the city: 32 points a unit, a tower three wide and fifteen high, its lower half repeats
BODY = ('#372c86', .5, .10); DARK = ('#1f1852', .6, .08); neon = lambda c, e=1.6: (c, .4, e)
CY, MG, YE, GR = neon('#18e4ff'), neon('#ff2fa4'), neon('#ffd84a', 1.2), neon('#4dffb0'); H = 7.5
def bar(k, loc, s, m, ol=False, rot=(0, 0, 0)): return k.ell(loc, s, m, ol, rot, fn=box)
def tall(kind):
    k = Kit('#0b0828', 35 if kind != 'jelly' else 0, 0, .05); rng = random.Random({'block': 3, 'jelly': 5, 'sign': 9}[kind]); top = {'block': 5.9, 'jelly': 5.0, 'sign': 5.4}[kind]
    if kind == 'jelly': lathe(k, (0, 0, 0), [(1.18, -8.5), (1.18, top)], BODY)
    else: bar(k, (0, 0, (top-9)/2), (1.02, 1.02, (top+9)/2), BODY, True)
    for part in (0, -H):
        g = random.Random(11)
        for row in range(10):
            z = part+row*.75+.37
            if z > top-.4: continue
            if kind == 'jelly':
                if row % 5 == 2: ring(k, (0, 0, z), 1.24, .075, MG if row == 2 else CY, ol=False)
                else:
                    for i in range(7): a = math.radians(-162+i*24); k.ell((1.18*math.cos(a), 1.18*math.sin(a), z), (.13, .06, .17), g.choice((CY, YE, GR, DARK, DARK)), False, (0, 0, math.degrees(a)+90))
            else:
                for i in range(4):
                    for side in (0, 1):
                        if kind == 'sign' and side == 0: continue
                        u = -.72+i*.48; m = g.choice((CY, CY, YE, DARK, DARK, MG) if kind == 'block' else (YE, YE, GR, DARK, DARK)); bar(k, (u, -1.02, z) if side == 0 else (-1.02, u, z), (.15, .03, .22) if side == 0 else (.03, .15, .22), m)
        if kind != 'jelly': bar(k, (0, 0, part), (1.1, 1.1, .07), DARK, True)
        if kind == 'sign':      # a column of neon: fish, bubbles, a wave
            bar(k, (.2, -1.12, part+3.7 if part else part+2.6), (.42, .08, 3.1 if part else 2.3), DARK, True)
            for q in range(5 if part else 4):
                z = part+1.0+q*1.25-(.0 if part else .2)
                if q % 2: ring(k, (.2, -1.24, z), .2, .05, CY, (90, 0, 0), False); k.ell((.28, -1.24, z+.36), (.08, .05, .08), CY, False)
                else: k.ell((.16, -1.24, z), (.24, .05, .15), MG, False); k.cone((.58, -1.24, z), (-1, 0, 0), .16, .24, MG, False)
    if kind == 'block':
        bar(k, (0, 0, top+.05), (1.14, 1.14, .09), MG, False); bar(k, (0, 0, top+.4), (.6, .6, .35), BODY, True); k.ell((0, 0, top+1.0), (.05, .05, .5), DARK, True); k.ell((0, 0, top+1.35), (.12, .12, .12), neon('#ff5050', 2), False)
        for a in (-1, 1): bar(k, (a*1.03, -1.03, (top-9)/2), (.05, .05, (top+9)/2), MG)
    elif kind == 'jelly':
        lathe(k, (0, 0, top), soft([(1.3, -.1), (1.42, .3), (1.25, 1.0), (.8, 1.55), (.05, 1.8)]), ('#ff5cc0', .25, .7)); ring(k, (0, 0, top-.1), 1.36, .09, CY, ol=False)
        for x, z, q in ((-.6, .9, .2), (.1, 1.2, .16), (.62, .7, .22)): k.ell((x, -math.sqrt(max(0, 1.7-x*x))*.86, top+z), (q, .08, q), neon('#ffd0f0', 1), False)
    else:
        for i, q in enumerate((1.25, .95, .6)): lathe(k, (0, 0, top+i*.55), [(q*1.18, 0), (q*.72, .42)], ('#2fb6d8', .4, .5), n=4, rot=(0, 0, 45)); 
        k.ell((0, 0, top+1.75), (.12, .12, .3), YE, True)
    return k
for n in ('block', 'jelly', 'sign'): shot('tower-'+n, lambda: tall(n), 96, 480, 3.0, 0, DEEP, ('#5050d0', .45), .0)
# --- the jaws from inside
def jaw(up):
    k = Kit('#24104a', 0, 0, .06); s = 1 if up else -1
    for i in range(11): x = (i-5)*1.05; k.ell((x, .3, s*(1.35+.05*(i % 2))), (.8, .7, .75), ('#b0276f', .3, .25)); [k.ell((x+.5*(j & 1), .5, s*(1.35+.8*j)), (.8, .7, .75), ('#8a1c60', .3, .2)) for j in (1, 2, 3)]
    for i in range(10): x = (i-4.5)*1.02; l = (2.1, 1.55)[i % 2] if up else (1.5, 2.0)[i % 2]; k.cone((x, -.2, s*.95), (0, -.05, -s), .46, l, ('#fff6e0', .25, .3))
    return k
for n, up in (('jaw-up', True), ('jaw-low', False)): shot(n, lambda: jaw(up), 336, 160, 10.5*336/336, 1.1 if up else -1.1, DAY, ('#a8b8ff', .5), 0)
# --- letters, in grey: paint.py gives them their metal
def letter(c):
    k = Kit('#101010', 0, 0, .16); g = ('#d8d8d8', .25, .05); B = lambda x, z, w, h, t=0: bar(k, (x, 0, z), (w, .42, h), g, True, (0, t, 0))
    if c == 'A': B(-.52, 1.5, .31, 1.62, 17); B(.52, 1.5, .31, 1.62, -17); B(0, .95, .6, .25)
    if c == 'X': B(0, 1.5, .33, 1.74, 32); B(0, 1.5, .33, 1.74, -32)
    if c == 'O': o = ring(k, (0, 0, 1.5), .86, .36, g, (90, 0, 0)); o.scale = (1, 1.32, 1)
    if c == 'N': B(-.8, 1.5, .31, 1.55); B(.8, 1.5, .31, 1.55); B(0, 1.5, .31, 1.6, -31)
    if c == 'E': B(-.7, 1.5, .33, 1.55); B(.1, 2.78, 1.05, .29); B(0, 1.5, .85, .27); B(.1, .22, 1.05, .29)
    if c == 'F': B(-.7, 1.5, .33, 1.55); B(.1, 2.78, 1.05, .29); B(0, 1.55, .85, .27)
    if c == 'I': B(0, 1.5, .36, 1.55)
    if c == 'H': B(-.75, 1.5, .33, 1.55); B(.75, 1.5, .33, 1.55); B(0, 1.5, .7, .28)
    if c == 'T': B(0, 1.4, .35, 1.45); B(0, 2.75, 1.1, .31)
    if c == 'K': B(-.72, 1.5, .33, 1.55); B(.2, 2.15, .31, 1.05, 45); B(.2, .85, .31, 1.05, -45)
    if c == 'R': B(-.75, 1.5, .33, 1.55); o = ring(k, (-.05, 0, 2.12), .62, .3, g, (90, 0, 0)); o.scale = (1.15, .98, 1); B(.45, .75, .31, .85, -28)
    if c == 'D': B(-.75, 1.5, .33, 1.55); o = ring(k, (-.15, 0, 1.5), .9, .33, g, (90, 0, 0)); o.scale = (1, 1.36, 1)
    if c == 'U': B(-.75, 1.75, .33, 1.3); B(.75, 1.75, .33, 1.3); B(0, .3, .62, .31); B(-.5, .48, .4, .3, 45); B(.5, .48, .4, .3, -45)
    if c == 'G': o = ring(k, (0, 0, 1.5), .86, .34, g, (90, 0, 0)); o.scale = (1, 1.32, 1); B(.6, 1.25, .55, .27); B(.85, .9, .3, .55)
    if c == '1': B(.1, 1.5, .36, 1.55); B(-.35, 2.5, .3, .6, 42)
    return k
for c in 'AXONEFIHTKRDUG1': shot('letter-'+c, lambda: letter(c), 64, 96, 2.6, 1.5, (((-4, -9, 9), 1300, 5, '#ffffff'), ((6, -6, 0), 500, 5, '#ffffff')), ('#ffffff', .4), .0)

# --- from behind, and the giant's inside
for i, p in enumerate(('jump', 'fall')): shot(f'back{i}', lambda: axo(p, 180, (-9, 9)[i], 14), 128, 128, 3.6, 1.2)
def gum():
    k = Kit('#3a0a3c', 0, 0, .06); k.ell((0, 0, 0), (1.35, .9, 1.35), ('#d83c86', .25, .15)); rng = random.Random(2)
    for i in range(9): a = i*2.4; q = .25+.09*i; k.ell((q*math.cos(a), -.8*math.sqrt(max(.05, 1-(q/1.35)**2)), q*math.sin(a)), (.17, .1, .17), ('#ff86b8', .2, .25), False)
    return k
shot('gum', gum, 96, 96, 2.95, 0)
