"""python gen/disc.py: build/demo.iso, the disc: the program, its solids and pictures, the director's rows and the song."""
import struct, os
pad = lambda b, k=2048: b+bytes(-len(b) % k); both = lambda n: struct.pack('<I', n)+struct.pack('>I', n)
def entry(name, at, n, kind): r = bytes([0])+both(at)+both(n)+bytes([126, 12, 30, 0, 0, 0, 0, kind, 0, 0, 1, 0, 0, 1, len(name)])+name; r += bytes(len(r)+1 & 1); return bytes([len(r)+1])+r
def build():
    B = 'build/'; cnf = b'BOOT2 = cdrom0:\\DEMO.ELF;1\r\nVER = 1.00\r\nVMODE = NTSC\r\n'; F = [('DEMO.ELF', B+'demo.elf'), ('ROWS.BIN', B+'rows.bin'), ('SCENES.BIN', B+'scenes.bin'), ('SONG.BIN', B+'song.bin'), ('SYSTEM.CNF', None)]; at = 32; L = []
    for n, p in F: size = os.path.getsize(p) if p else len(cnf); L.append((n, p, at, size)); at += -(-size//2048)
    end = at+150; root = entry(b'\0', 20, 2048, 2)+entry(b'\1', 20, 2048, 2)+b''.join(entry(n.encode()+b';1', a, z, 0) for n, _, a, z in L); text = lambda t, n: t.encode().ljust(n)
    v = b'\1CD001\1\0'+text('PLAYSTATION', 32)+text('AXO_NEON', 32)+bytes(8)+both(end)+bytes(32)+b'\1\0\0\1'*2+b'\0\x08\x08\0'+both(10)+struct.pack('<2I', 18, 0)+struct.pack('>2I', 19, 0)+entry(b'\0', 20, 2048, 2)[:34]+text('', 128*4)+text('', 37*3)+(b'0'*16+b'\0')*4+b'\1'
    path = lambda e: b'\1\0'+struct.pack(e+'IH', 20, 1)+b'\0\0'
    with open(B+'demo.iso', 'wb') as f:
        f.write(bytes(16*2048)+pad(v)+pad(b'\xffCD001\1')+pad(path('<'))+pad(path('>'))+pad(root)); f.write(bytes(32*2048-f.tell()))
        for _, p, a, _ in L: assert f.tell() == a*2048; f.write(pad(open(p, 'rb').read() if p else cnf))
        f.truncate(end*2048)
    print('the disc:', at*2048 >> 20, 'MB written of', end*2048 >> 20)
if __name__ == '__main__': build()
