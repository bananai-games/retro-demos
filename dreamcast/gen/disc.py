"""python gen/disc.py: build/demo.gdi, a disc from build/demo.bin (the program), the song and the scenes that have been made.
The table the program looks for lies 2048 sectors after the beginning of the big track."""
import sys, os, struct; sys.path.insert(0, 'gen')
import song
BASE, FIRST, ROOM = 45000, 2048, 13312*1024; pad = lambda b, k=2048: b+bytes(-len(b) % k)
def starter(boot):
    """The first sixteen sectors: KallistiOS's free starter, with our names."""
    b = bytearray(open('../tools/dc/kos/utils/makeip/rsrc/templates/ip.tmpl', 'rb').read())
    for at, n, t in ((0x00, 16, 'SEGA SEGAKATANA'), (0x10, 16, 'SEGA ENTERPRISES'), (0x20, 16, '0000 GD-ROM1/1'), (0x30, 8, 'JUE'), (0x38, 8, 'E000F10'), (0x40, 10, 'T0000'), (0x4a, 6, 'V1.000'), (0x50, 16, '20261230'), (0x60, 16, boot), (0x70, 16, 'BANANAI'), (0x80, 128, 'AXO NEON DEMO')): b[at:at+n] = t.encode().ljust(n)
    return pad(bytes(b[:32768]), 32768)
both = lambda n: struct.pack('<I', n)+struct.pack('>I', n)
def entry(name, at, n, kind): r = bytes([0])+both(at)+both(n)+bytes([126, 12, 30, 0, 0, 0, 0, kind, 0, 0, 1, 0, 0, 1, len(name)])+name; r += bytes(len(r)+1 & 1); return bytes([len(r)+1])+r
def scenes(): return [k for k in range(1, 7) if os.path.exists(f'build/scene{k}.bin')]
def data():
    snd, notes, nn = song.build(); c = bytearray(); so = []
    for _, b, n, l, _ in snd: c += bytes(-len(c) % 32); so.append((len(c), len(b), n, song.RATE, l)); c += b
    c += bytes(-len(c) % 32); a = len(c); c += b''.join(struct.pack('<4Ii', *q) for q in so); b = len(c); c += notes; o = bytearray(2048); at = len(o)//2048; o += pad(bytes(c)); S, first, R = [], 0, []
    for k in scenes(): d, p = (open(f'build/scene{k}.{e}', 'rb').read() for e in ('bin', 'pic')); n, = struct.unpack('<I', d[:4]); S.append(struct.pack('<5I', first, n, len(o)//2048, len(d), len(p))); first += n; o += pad(d)+pad(p); R.append((len(pad(d)), len(pad(p))))
    for i, (d, p) in enumerate(R): most = d+p+(R[i-1][0] if i else 0); print('scene', scenes()[i], 'asks for', most//1024, 'KB of', ROOM//1024); assert most <= ROOM
    t = struct.pack('<9I', 0x4f58412e, len(S), first, at, len(c), len(so), a, nn, b)+b''.join(S); o[:len(t)] = t; return bytes(o), first
def build():
    code = open('build/demo.bin', 'rb').read(); assert len(code) < (FIRST-32)*2048; files, pictures = data(); boot = BASE+24
    root = entry(b'\0', BASE+20, 2048, 2)+entry(b'\1', BASE+20, 2048, 2)+entry(b'1ST_READ.BIN;1', boot, len(code), 0)+entry(b'SCENES.BIN;1', BASE+FIRST, len(files), 0)
    text = lambda t, n: t.encode().ljust(n); tail = 16; size = FIRST+len(files)//2048+tail
    v = b'\1CD001\1\0'+text('SEGAKATANA', 32)+text('AXO_NEON', 32)+bytes(8)+both(BASE+size)+bytes(32)+b'\1\0\0\1'*2+b'\0\x08\x08\0'+both(10)+struct.pack('<2I', BASE+18, 0)+struct.pack('>2I', BASE+19, 0)+entry(b'\0', BASE+20, 2048, 2)[:34]+text('', 128*4)+text('', 37*3)+(b'0'*16+b'\0')*4+b'\1'
    path = lambda e: b'\1\0'+struct.pack(e+'IH', BASE+20, 1)+b'\0\0'; o = starter('1ST_READ.BIN')+pad(v)+pad(b'\xffCD001\1')+pad(path('<'))+pad(path('>'))+pad(root)+bytes(3*2048)+pad(code); o += bytes(FIRST*2048-len(o))+files+bytes(tail*2048)
    open('build/track03.bin', 'wb').write(o); open('build/track01.bin', 'wb').write(bytes(2048*300)); open('build/track02.raw', 'wb').write(bytes(2352*300))
    open('build/demo.gdi', 'w', newline='\r\n').write(f'3\n1 0 4 2048 track01.bin 0\n2 450 0 2352 track02.raw 0\n3 {BASE} 4 2048 track03.bin 0\n'); open('build/pictures.txt', 'w').write(str(pictures)); print('the disc:', len(o)//1024, 'KB,', pictures, 'pictures')
if __name__ == '__main__': build()
