"""A small assembler for the programs that the NV2A runs on each corner. A line is one instruction, or two joined by "+": one for
the four-way unit and one for the unit that divides. It has at most one constant and one input."""
import re, struct
MAC = dict(zip('nop mov mul add mad dp3 dph dp4 dst min max slt sge arl'.split(), range(14))); ILU = dict(zip('nop mov rcp rcc rsq exp log lit'.split(), range(8)))
OUT = dict(oPos=0, oD0=3, oD1=4, oFog=5, oPts=6, oT0=9, oT1=10, oT2=11, oT3=12); FIELDS = dict(ilu=(1, 25), mac=(1, 21), c=(1, 13), v=(1, 9), an=(1, 8), asw=(1, 0), ar=(2, 28), am=(2, 26), bn=(2, 25), bsw=(2, 17), br=(2, 13), bm=(2, 11), cn=(2, 10), csw=(2, 2), cr=(2, 0), cr2=(3, 30), cm=(3, 28), mm=(3, 24), r=(3, 20), im=(3, 16), om=(3, 12), orb=(3, 11), o=(3, 3), mux=(3, 2), a0=(3, 1), end=(3, 0))
def mask(s): return sum(8 >> 'xyzw'.index(c) for c in s) if s else 15
def assemble(text):
    o = []
    for line in text.strip().split('\n'):
        line = line.split(';')[0].strip()
        if not line: continue
        w = [0, 0, 0, 0]; seen = {}
        def put(k, x): i, at = FIELDS[k]; w[i] |= x << at
        def one(k, x):          # the constant and the input are the same for the whole line
            assert seen.setdefault(k, x) == x, line; (w.__setitem__(1, w[1] & ~(0xff << 13 if k == 'c' else 15 << 9)), put(k, x))
        def source(q, s):
            m = re.fullmatch(r'(-?)(r|v|c|oPos)(\d*)(\[(?:a0\+)?(\d+)\])?(?:\.([xyzw]+))?', s); assert m, (line, s); neg, kind, n, _, n2, sw = m.groups(); sw = sw or 'xyzw'; sw += sw[-1]*(4-len(sw)); z = 0
            for ch in sw: z = z << 2 | 'xyzw'.index(ch)
            put(q+'n', neg == '-'); put(q+'sw', z); n = 12 if kind == 'oPos' else int(n2 if n2 is not None else n)
            if kind == 'c': put(q+'m', 3); one('c', n); 'a0' in s and put('a0', 1) if not w[3] & 2 else None
            elif kind == 'v': put(q+'m', 2); one('v', n)
            else:
                put(q+'m', 1)
                if q == 'c': put('cr', n >> 2); put('cr2', n & 3)
                else: put(q+'r', n)
        two = [p.strip() for p in line.split('+ ')]
        for p in two:
            op, rest = p.split(None, 1); d, *S = [x.strip() for x in rest.split(',')]; ilu = op in ILU and op != 'mov' or op == 'imov'; op = 'mov' if op == 'imov' else op
            if op == 'arl': put('mac', 13); source('a', S[0]); continue
            D, _, m = d.partition('.'); m = mask(m)
            if ilu:
                put('ilu', ILU[op]); source('c', S[0])
                if D in OUT: put('om', m); put('orb', 1); put('o', OUT[D]); put('mux', 1)
                else: assert len(two) == 1 or D == 'r1', line; put('im', m); len(two) == 1 and put('r', int(D[1:]))
            else:
                put('mac', MAC[op]); [source(q, x) for q, x in zip('ac' if op == 'add' else 'abc', S)]
                if D in OUT: put('om', m); put('orb', 1); put('o', OUT[D])
                else: put('mm', m); put('r', int(D[1:]))
        [w.__setitem__(i, w[i] | 1 << at) for i, at in (FIELDS[q+'m'] for q in 'abc') if not w[i] >> at & 3]          # what is not used is still read: from a register
        o.append(w)
    assert len(o) <= 136, len(o); o[-1][3] |= 1; return o
# ---- what every program begins or ends with. c0-2 the solid's place, c3 its colour, c4-7 from the world to the screen, c8 the eye,
# c9 where the great light is, c11 and c12 the light from below and above, c13-20 four lamps, c21-23 the map of the shadows,
# c24 = 0, .5, 1, 2, c25 = how far the pose, time, soft or not, c26 = the fog: from, 1/how long, c27 = the way of the picture,
# c64-c67 the great light and its map, c65 the sky that shines in things, c68 the light on the street, c69-c71 glass, c72 light through water
BODY = """
mov r0, v0
mad r0.xyz, v4, c25.x, r0
mov r3.xyz, v1
mad r3.xyz, v5, c25.x, r3
"""
SOFT = """
mul r5.x, v6.x, c27.z            ; how far along the arm, in pieces
exp r6.y, r5.x
arl a, r5.x
mov r7, c[a0+30]
add r8, c[a0+31], -r7
mad r7, r8, r6.y, r7             ; where the arm's middle is, and how it leans
mov r0, v0
mov r3.xyz, v1
mad r0.x, r7.w, v0.x, r7.x
mad r0.y, -r7.z, v0.x, r7.y
mul r9.xy, r7.wz, v1.x
mad r3.x, r7.z, v1.y, r9.x
mad r3.y, r7.w, v1.y, -r9.y
"""
WORLD = """
mov r0.w, c24.z
dp4 r2.x, r0, c0
dp4 r2.y, r0, c1
dp4 r2.z, r0, c2
mov r2.w, c24.z
dp3 r4.x, r3, c0
dp3 r4.y, r3, c1
dp3 r4.z, r3, c2
dp3 r4.w, r4, r4
rsq r4.w, r4.w
mul r4.xyz, r4, r4.w
"""
SCREEN = """
dp4 r5.x, r2, c4
dp4 r5.y, r2, c5
dp4 r5.z, r2, c6
dp4 r5.w, r2, c7
rcc r6.x, r5.w
mul oPos.xyz, r5, r6.x
mov oPos.w, r5
"""
FOG = """
add r6.y, r5.w, -c26.x
mad r6.y, -r6.y, c26.y, c26.z
max r6.y, r6.y, c26.w
min oFog.x, r6.y, c24.z
"""
def lamp(k): return f"""
add r7.xyz, c{13+2*k}, -r2
dp3 r7.w, r7, r7
rsq r8.x, r7.w
mul r8.y, r7.w, c{13+2*k}.w
add r8.y, c24.z, -r8.y
max r8.y, r8.y, c24.x
mul r8.y, r8.y, r8.y
dp3 r8.z, r7, r4
mul r8.z, r8.z, r8.x
mad r8.z, r8.z, c24.y, c24.y
mul r8.y, r8.y, r8.z
mad r10.xyz, r8.y, c{14+2*k}, r10
"""
LAMPS = """
mad r8.x, r4.y, c24.y, c24.y
mov r9, c11
add r10.xyz, c12, -r9
mad r10.xyz, r10, r8.x, r9
"""+''.join(map(lamp, range(4)))
EYE = """
add r7.xyz, c8, -r2
dp3 r7.w, r7, r7
rsq r7.w, r7.w
mul r7.xyz, r7, r7.w
"""
RIM = """
dp3 r8.x, r7, r4
max r8.x, r8.x, c24.x
add r8.x, c24.z, -r8.x
mul r8.y, r8.x, r8.x
mul r8.y, r8.y, r8.x
"""
LAMP_ = """
mov r1.xyz, c66                  ; to the great light: far away, or at a place
mad r1.xyz, -r2, c66.w, r1
dp3 r1.w, r1, r1
mul r6.y, r1.w, c67.w
add r6.y, c24.z, -r6.y
max r6.y, r6.y, c24.x
mul r6.y, r6.y, r6.y             ; what is left of it here
rsq r5.w, r1.w
mul r1.xyz, r1, r5.w
"""
MAP = """
dp4 oT3.x, r2, c21
dp4 oT3.y, r2, c22
dp4 oT3.z, r2, c23
dp4 oT3.w, r2, c64
"""
COLOURS = """
mul oD1.xyz, r10, c24.y
mul oD0, v3, c3
mov oT0, v9
"""+MAP
SKIN = LAMPS+EYE+RIM+COLOURS+"mov oD1.w, r8.y\nmov oT1.xyz, r4\nadd oT2.xyz, r7, c9\n"
# what the sky above would show in it, as a picture that slides: c65 = how low it is, how large, how it goes with the place, how far it has gone
SKY = """
dp3 r8.w, r7, r4
add r8.w, r8.w, r8.w
mad r9.xyz, r4, r8.w, -r7
max r8.x, r9.y, -r9.y
add r8.x, r8.x, c65.x
rcp r8.x, r8.x
mul r9.xy, r9.xz, r8.x
mul r9.xy, r9, c65.y
mad r9.xy, r2.xz, c65.z, r9
mov oT2.x, r9.x
add oT2.y, r9.y, c65.w
"""
CHROME = LAMPS+EYE+RIM+COLOURS+"mov oD1.w, r8.y\nmov oT1.xyz, r4\n"+SKY
WEB = LAMPS+EYE+RIM+COLOURS+"""
mov oD1.w, r8.y
mov oT1.xyz, r4
mad r9.xy, r2.y, c72.x, r2.xz
mul r9.xy, r9, c72.y
add oT2.x, r9.x, c72.z
add oT2.y, r9.y, c72.w
"""
TORCH = LAMPS+LAMP_+COLOURS+"mov oD1.w, r6.y\nmov oT1.xyz, r4\nmov oT2.xyz, r1\n"
# metal with something carved in it: the light is given as the carving sees it; v7 = which way its picture goes
CARVED = LAMPS+EYE+LAMP_+COLOURS+"""
mov oD1.w, r6.y
dp3 r11.x, v7, c0
dp3 r11.y, v7, c1
dp3 r11.z, v7, c2
dp3 r11.w, r11, r11
rsq r11.w, r11.w
mul r11.xyz, r11, r11.w
mul r9.xyz, r4.yzx, r11.zxy
mad r9.xyz, -r4.zxy, r11.yzx, r9
mul r9.xyz, r9, v7.w
dp3 oT1.x, r1, r11
dp3 oT1.y, r1, r9
dp3 oT1.z, r1, r4
add r7.xyz, r7, r1
dp3 oT2.x, r7, r11
dp3 oT2.y, r7, r9
dp3 oT2.z, r7, r4
"""
PANE = EYE+RIM.replace("max r8.x, r8.x, c24.x", "max r8.x, r8.x, -r8.x")+"""
mul r9.xy, r5, r6.x              ; the point of the picture that lies behind
dp3 r8.x, r4, c69
dp3 r8.z, r4, -c70
mad r9.xy, r8.xz, c71.x, r9
add oT1.xy, r9, -c71.y
mad oT0.xy, v9, c71.z, c71.w
mul oD0, v3, c3
mov oD1.xyz, c24.x
mov oD1.w, r8.y
"""+SKY
PLAIN = """
mul oD0, v3, c3
mov oT0, v9
"""
DEPTH = "mov oD0, c24.z\n"
# the street is not a solid: each corner of a net on the screen looks where its ray meets the ground
STREET = """
mov r0, v0
mul r1.xyz, r0.x, c28            ; the ray through this point of the screen
mad r1.xyz, r0.y, c29, r1
add r1.xyz, r1, c27
rcc r3.x, r1.y
mul r3.x, r3.x, -c8.y            ; how long until it is on the ground
mad r2.xyz, r1, r3.x, c8
mov r2.w, c24.z
dp4 r5.z, r2, c6
dp4 r5.w, r2, c7
rcc r6.x, r5.w
mul oPos.z, r5.z, r6.x
mov oPos.xy, v9
mov oPos.w, c24.z
mov r4, c24.xzx
"""+FOG+LAMPS+EYE+"""
add r8.x, c24.z, -r7.y
mul r8.y, r8.x, r8.x
mul r8.y, r8.y, r8.y
mad oD0.w, r8.y, c10.y, c10.x    ; the flatter we look, the more it is a mirror
mul oD0.xyz, r10, c24.y
KEY_mul r9.xy, r2.xz, c10.z
mul oT0.xy, r9, r6.x
mov oT0.w, r6.x
mov oT1.xy, v10
mul oT2.xy, r9, r6.x
mov oT2.w, r6.x
dp4 r8.x, r2, c21
dp4 r8.y, r2, c22
dp4 r8.z, r2, c23
mul oT3.xyz, r8, r6.x
mov oT3.w, r6.x
"""
STREET_T = STREET.replace('KEY_', LAMP_+'mul r1.y, r1.y, r6.y\nmul oD1.xyz, r1.y, c68\n').replace('mul oT3.xyz, r8, r6.x\nmov oT3.w, r6.x', 'dp4 r8.w, r2, c64\nmul oT3, r8, r6.x'); STREET = STREET.replace('KEY_', 'mov oD1.xyz, c68\n')
# rain: v0 = where in the box, v1.x = which end, v1.y = which side; the drops fall and come back by themselves
RAIN = """
add r0.xyz, v0, c28              ; how far they have fallen; the box goes with the eye
exp r1.y, r0.x
mov r2.x, r1.y
exp r1.y, r0.y
mov r2.y, r1.y
exp r1.y, r0.z
mov r2.z, r1.y
add r2.xyz, r2, -c24.y
mul r2.xyz, r2, c27.y
add r2.xyz, r2, c8
mad r2.xyz, v1.x, c29, r2
mov r2.w, c24.z
dp4 r5.x, r2, c4
dp4 r5.y, r2, c5
dp4 r5.z, r2, c6
dp4 r5.w, r2, c7
rcc r6.x, r5.w
mul r5.xyz, r5, r6.x
mad r5.x, v1.y, c27.z, r5.x
mov oPos, r5
mul r7.x, r5.w, c27.w
min r7.x, r7.x, c24.z
mul oD0.xyz, c3, v3
mul oD0.w, c3.w, r7.x
mov oT0, v9
"""
CONFETTI = RAIN.replace("mad r5.x, v1.y, c27.z, r5.x", """mul r7.y, v1.y, c27.z
mul r8.x, v0.x, c30.x
add r8.x, r8.x, c30.y
exp r8.y, r8.x
add r8.y, r8.y, -c24.y
mul r7.y, r7.y, r8.y
mad r5.x, r7.y, r6.x, r5.x""")
FLAT = """
mov oPos, v0
mov oD0, v3
mov oT0, v9
mov oT1, v10
mov oT2, v11
mov oT3, v12
"""
B_, A_ = BODY+WORLD+SCREEN, SOFT+WORLD+SCREEN
ALL = dict(SKIN=B_+FOG+SKIN, ARM=A_+FOG+SKIN, WEB=B_+FOG+WEB, ARM_WEB=A_+FOG+WEB, TORCH=B_+FOG+TORCH, ARM_TORCH=A_+FOG+TORCH, CHROME=B_+FOG+CHROME, CARVED=B_+FOG+CARVED, PANE=B_+FOG+PANE, PLAIN=B_+FOG+PLAIN, DEPTH=B_+DEPTH, DEPTH_ARM=A_+DEPTH, STREET=STREET, STREET_TORCH=STREET_T, RAIN=RAIN, CONFETTI=CONFETTI, FLAT=FLAT)
def header():
    o = ['/* written by gen/vsh.py */', 'enum { '+', '.join('VP_'+n for n in ALL)+', PROGRAMS };']; at = [0]
    W = []
    for n, t in ALL.items(): W += assemble(t); at.append(len(W))
    o += [f'static const unsigned short vp_at[] = {{ {", ".join(map(str, at))} }};', 'static const unsigned vp[][4] = {', *('    { '+', '.join(f'0x{x:08x}' for x in w)+' },' for w in W), '};']; return '\n'.join(o)+'\n', {n: b-a for n, a, b in zip(ALL, at, at[1:])}
if __name__ == '__main__':
    import os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); t, n = header(); open('build/vp.h', 'w').write(t); print('programs:', n, sum(n.values()))
