"""python gen/micro.py: build/micro.vsm, what runs on VU1. Each program takes a handful of corners and hands the GS their
triangles. The bodies of the loops are written here one instruction after the other; `packed` puts them two by two, an upper and
a lower one, as early as what they need is ready.

VU1's memory: 0 to 31 what holds for a whole solid, then two halves of 496, one being filled while the other is drawn. In a half:
how many corners, the corners, and from OUT on what goes to the GS.
  0-3 the way to the screen   4 middle, z's scale   5 its offset, fog   6-9 the lights, by axis   10-13 their colours   14 poses
  15 the GIF tag   16-18 how the eye sees a normal   19 for skins that look like something else   20 where the picture begins, and how big it is"""
import re
def regs(op):
    """What an instruction writes and reads: names of registers, field by field."""
    t = op.split(None, 1); name, args = t[0], [a.strip() for a in t[1].split(',')] if len(t) > 1 else []; base, _, f = name.partition('.'); f = f or 'xyzw'; W, R = set(), set()
    def vf(a, fields): m = re.match(r'vf(\d+)([xyzw]?)$', a); return {f'vf{m[1]}{c}' for c in (m[2] or fields)} if m and m[1] != '00' else set()
    def vi(a): m = re.search(r'vi(\d+)', a); return {'vi'+m[1]} if m and m[1] != '00' else set()
    if base in ('lqi', 'lq'): W |= vf(args[0], f); R |= vi(args[1]); base == 'lqi' and W.update(vi(args[1]))
    elif base in ('sqi', 'sq'): R |= vf(args[0], f) | vi(args[1]); W.add('mem'); base == 'sqi' and W.update(vi(args[1]))
    elif base == 'mtir': W |= vi(args[0]); R |= vf(args[1], '')
    elif base == 'mfir': W |= vf(args[0], f); R |= vi(args[1])
    elif base == 'div': W.add('Q'); R |= vf(args[1], '') | vf(args[2], '')
    elif base == 'fcand': W.add('vi01'); R.add('clip')
    elif base.startswith('clip'): W.add('clip'); R |= vf(args[0], 'xyz') | vf(args[1], '')
    elif base in ('iaddiu', 'isubiu', 'iadd', 'iand', 'ior', 'iaddi', 'isub'): W |= vi(args[0]); R |= vi(args[1]) | (vi(args[2]) if args[2].startswith('vi') else set())
    else:
        W |= {'acc'+c for c in f} if args[0] == 'acc' else vf(args[0], f)
        if base.startswith('madd') or base.startswith('msub'): R |= {'acc'+c for c in f}
        for a in args[1:]: R |= {'Q'} if a == 'q' else vf(a, f)
    return W, R
UPPER = ('add', 'sub', 'mul', 'madd', 'msub', 'max', 'mini', 'itof', 'ftoi', 'clip'); upper = lambda op: op.startswith(UPPER)
late = lambda op, r: 7 if r == 'Q' else 1 if r.startswith(('vi', 'acc', 'mem')) else 4
def packed(ops, tail):
    """tail: how the loop ends, lower instructions for the last lines: the branch and what follows it."""
    ops = [o.strip() for o in ops.strip().split('\n') if o.strip() and not o.strip().startswith(';')]; I = [regs(o) for o in ops]; pre = [[] for _ in ops]
    for j, (w, r) in enumerate(I):
        for i in range(j):
            a, b = I[i]
            for q in a & r: pre[j].append((i, late(ops[i], q)))
            for q in a & w: pre[j].append((i, 1 if q.startswith(('vi', 'acc', 'mem')) else max(1, late(ops[i], q)-late(ops[j], q)+1)))
            if b & w: pre[j].append((i, 0))
    high = [0]*len(ops)
    for j in range(len(ops)-1, -1, -1):
        for i, l in pre[j]: high[i] = max(high[i], high[j]+max(l, 1))
    at, lines = {}, []; todo = set(range(len(ops))); t = 0
    while todo:
        row = [None, None]
        for j in sorted(todo, key=lambda j: (-high[j], j)):
            k = 0 if upper(ops[j]) else 1
            if row[k] is None and all(i in at and at[i]+l <= t for i, l in pre[j]):
                o = at.get('row'); other = row[1-k]
                if other is not None and I[other][0] & I[j][0]: continue
                if other is not None and I[other][0] & I[j][1] and any(i == other for i, _ in pre[j]): continue
                row[k] = j; at[j] = t; todo.discard(j)
        lines.append(row); t += 1
    out = [[ops[a] if a is not None else 'nop', ops[b] if b is not None else 'nop'] for a, b in lines]
    for k, op in enumerate(tail):        # the last lines, where nothing else is below
        out.append(['nop', op])
    return out
def text(lines): return '\n'.join(f'    {a:<34} {b}' for a, b in lines)
BEGIN = '''lq vf01, 0(vi00)
lq vf02, 1(vi00)
lq vf03, 2(vi00)
lq vf04, 3(vi00)
lq vf05, 4(vi00)
lq vf06, 5(vi00)
lq vf07, 6(vi00)
lq vf08, 7(vi00)
lq vf09, 8(vi00)
lq vf10, 9(vi00)
lq vf11, 10(vi00)
lq vf12, 11(vi00)
lq vf13, 12(vi00)
lq vf14, 13(vi00)
lq vf15, 14(vi00)
lq vf16, 15(vi00)
lq vf26, 16(vi00)
lq vf27, 17(vi00)
lq vf28, 18(vi00)
lq vf29, 19(vi00)
lq vf30, 20(vi00)
iaddiu vi10, vi00, 0x7fff
iaddiu vi10, vi10, 1'''
GET = '''lqi.xyzw vf17, (vi02++)
lqi.xyz vf18, (vi02++)
{pose}
lqi.xy vf19, (vi02++)
mtir vi05, vf17w
itof0.xyz vf17, vf17
itof0.xyz vf18, vf18'''
POSE = '''lqi.xyz vf20, (vi02++)
lqi.xyz vf21, (vi02++)
itof0.xyz vf20, vf20
itof0.xyz vf21, vf21'''
MIX = '''mulax.xyz acc, vf17, vf15x
maddy.xyz vf17, vf20, vf15y
mulax.xyz acc, vf18, vf15x
maddy.xyz vf18, vf21, vf15y'''
PLACE = '''mulax.xyzw acc, vf01, vf17x
madday.xyzw acc, vf02, vf17y
maddaz.xyzw acc, vf03, vf17z
maddw.xyzw vf22, vf04, vf00w
clipw.xyz vf22xyz, vf22w
div q, vf00w, vf22w
mulw.x vf23, vf29, vf22w
addy.x vf23, vf23, vf29y
maxx.x vf23, vf23, vf00x
miniz.x vf23, vf23, vf29z
ftoi4.x vf23, vf23
mtir vi06, vf23x
'''
LIGHT = '''mulax.xyz acc, vf07, vf18x
madday.xyz acc, vf08, vf18y
maddaz.xyz acc, vf09, vf18z
maddw.xyz vf24, vf10, vf00w
maxx.xyz vf24, vf24, vf00x
mulax.xyzw acc, vf11, vf24x
madday.xyzw acc, vf12, vf24y
maddaz.xyzw acc, vf13, vf24z
maddw.xyzw vf25, vf14, vf00w
miniw.xyzw vf25, vf25, vf06w
ftoi0.xyzw vf25, vf25'''
SEEN = '''mulax.xyz acc, vf26, vf18x
madday.xyz acc, vf27, vf18y
maddz.xyz vf24, vf28, vf18z'''
SCREEN = '''mulq.xyz vf22, vf22, q
mulaw.xyz acc, vf06, vf00w
madd.xyz vf22, vf22, vf05
ftoi4.xyz vf22, vf22
fcand vi01, 0x3ffff
iaddiu vi01, vi01, 0x7fff
iand vi01, vi01, vi10
ior vi01, vi01, vi05
ior vi01, vi01, vi06
mfir.w vf22, vi01'''
SKIN = 'itof12.xy vf19, vf19\nmulaw.xy acc, vf30, vf00w\nmaddz.xy vf19, vf19, vf30z\nmulq.xy vf19, vf19, q\naddq.z vf19, vf00, q'
PUT = '''sq.xyz vf19, 0(vi03)
sq.xyzw vf25, 1(vi03)
sq.xyzw vf22, 2(vi03)
iaddiu vi03, vi03, 3
isubiu vi04, vi04, 1'''
BAKED = 'mul.xyzw vf25, vf18, vf14\nminiw.xyzw vf25, vf25, vf06w\nftoi0.xyzw vf25, vf25'
RIM = SEEN+"""
subw.w vf24, vf00, vf00w
subz.w vf24, vf00, vf24z
maxx.w vf24, vf24, vf00x
mulaw.xyzw acc, vf14, vf00w
maddw.xyzw vf25, vf11, vf24w
miniw.xyzw vf25, vf25, vf06w
ftoi0.xyzw vf25, vf25"""
SKY = 'mulax.xy acc, vf24, vf31x\nmaddw.xy vf19, vf31, vf00w\nmulq.xy vf19, vf19, q\naddq.z vf19, vf00, q'.replace('mulax.xy acc, vf24, vf31x\nmaddw.xy vf19, vf31, vf00w', 'mulx.xy vf19, vf24, vf31x\naddy.xy vf19, vf19, vf31y')
GLASS = SCREEN.replace('ftoi4.xyz vf22, vf22', 'mul.xy vf19, vf22, vf30\nadd.xy vf19, vf19, vf31\nmulz.x vf23, vf24, vf30z\nmulw.y vf23, vf24, vf30w\nadd.xy vf19, vf19, vf23\naddw.z vf19, vf00, vf00w\nftoi4.xyz vf22, vf22').replace('ior vi01, vi01, vi06\n', 'ior vi01, vi01, vi06\n')
DOT = """lqi.xyzw vf17, (vi02++)
lqi.xyzw vf25, (vi02++)
"""+PLACE+"""mulq.xyz vf22, vf22, q
mulaw.xyz acc, vf06, vf00w
madd.xyz vf22, vf22, vf05
mulw.xy vf23, vf30, vf17w
mulq.xy vf23, vf23, q
sub.xy vf20, vf22, vf23
add.xy vf21, vf22, vf23
addx.z vf20, vf22, vf00x
addx.z vf21, vf22, vf00x
ftoi4.xyz vf20, vf20
ftoi4.xyz vf21, vf21
fcand vi01, 0x3f
iaddiu vi01, vi01, 0x7fff
iand vi01, vi01, vi10
ior vi01, vi01, vi06
mfir.w vf20, vi01
mfir.w vf21, vi01
sq.xyzw vf27, 0(vi03)
sq.xyzw vf25, 1(vi03)
sq.xyzw vf20, 2(vi03)
sq.xyzw vf28, 3(vi03)
sq.xyzw vf21, 4(vi03)
iaddiu vi03, vi03, 5
isubiu vi04, vi04, 1"""
LAMP = """sub.xyz vf24, vf07, vf17
mul.xyz vf20, vf24, vf24
mul.xyz vf24, vf24, vf18
mul.xyz vf21, vf08, vf18
addy.x vf20, vf20, vf20y
addy.x vf24, vf24, vf24y
addy.x vf21, vf21, vf21y
addz.x vf20, vf20, vf20z
addz.x vf24, vf24, vf24z
addz.x vf21, vf21, vf21z
maxx.x vf24, vf24, vf00x
div q, vf24x, vf20x
mulaw.xyzw acc, vf14, vf00w
maddax.xyzw acc, vf12, vf21x
maddq.xyzw vf25, vf11, q
miniw.xyzw vf25, vf25, vf06w
ftoi0.xyzw vf25, vf25"""       # the lantern's: how it looks at it, over how far it is, twice
def corner(pose, look, skin, screen=SCREEN): return '\n'.join([GET.format(pose=POSE if pose else ''), MIX if pose else '', PLACE, look, skin, screen, PUT])
HALF, FIRST = 496, 32
def most(inward, outward): return (HALF-2)//(inward+outward)
# name: the loop, how many words of four a corner takes when it comes and when it leaves
PROGRAMS = dict(posed=(corner(1, LIGHT, SKIN), 5, 3), plain=(corner(0, LIGHT, SKIN), 3, 3), baked=(corner(0, BAKED, SKIN).replace('itof0.xyz vf18, vf18', 'itof0.xyzw vf18, vf18').replace('lqi.xyz vf18', 'lqi.xyzw vf18'), 3, 3),
    gleam=(corner(0, RIM, SKY), 3, 3), gleamp=(corner(1, RIM, SKY), 5, 3), glass=(corner(0, RIM, '', GLASS), 3, 3), dots=(DOT, 2, 5),
    lamp=('\n'.join([GET.format(pose=''), LAMP, PLACE, SKIN, SCREEN, PUT]), 3, 3))
def whole():
    whole.lines = []
    o = ['    .vu', '    .align 4', '    .global micro_begin', 'micro_begin:']
    for n, (body, i, u) in PROGRAMS.items():
        body = '\n'.join(l for l in body.split('\n') if 'subw.w vf24, vf00' not in l and not l.startswith('itof0.xyz vf19')); loop = packed(body, [f'ibne vi04, vi00, L_{n}', 'nop']); out = 1+i*most(i, u); print(n, len(loop), 'lines a corner,', most(i, u), 'at a time'); whole.lines.append(len(loop))
        o += [f'    .global micro_{n}', f'micro_{n}:', text([['nop', q] for q in BEGIN.split('\n')]+[['nop', 'lq vf31, 21(vi00)'], ['nop[e]', 'nop'], ['nop', 'nop']]), f'B_{n}:', text([['nop', q] for q in ('xtop vi02', 'lq vf16, 15(vi00)', 'ilw.x vi04, 0(vi02)', f'iaddiu vi03, vi02, {out}', f'iaddiu vi07, vi02, {out}', 'iaddiu vi02, vi02, 1', 'nop', 'nop', 'iadd vi01, vi04, vi10', 'sqi vf16, (vi03++)', 'isw.x vi01, 0(vi07)', 'nop')]), f'L_{n}:', text(loop), text([['nop', 'xgkick vi07'], ['nop[e]', 'nop'], ['nop', 'nop'], ['nop', f'b B_{n}'], ['nop', 'nop']])]
    return '\n'.join(o+['    .align 4', '    .global micro_end', 'micro_end:', ''])
if __name__ == '__main__': open('build/micro.vsm', 'w', newline='\n').write(whole()); open('build/lines.h', 'w', newline='\n').write('static const u8 LINES[8] = { '+', '.join(map(str, whole.lines))+' };\n')
