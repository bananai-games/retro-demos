"""The disc as the console wants it: its name, what starts it (src/boot.c), the demo, and then all that it reads while it plays."""
import struct
DOL, DATA = 0x10000, 0x100000; up = lambda n, k=2048: -(-n//k)*k
def disc():
    boot, dol, data = (open('build/'+n, 'rb').read() for n in ('boot.bin', 'demo.dol', 'demo.bin')); assert DOL+len(dol) < DATA-4096 and len(boot) < DOL-0x3000; fst = struct.pack('>6I', 0x1000000, 0, 2, 0, DATA, len(data))+b'demo.bin\0'; at = DATA-4096
    b = bytearray(DATA); b[:6] = b'GAXEAX'; b[8] = 0; struct.pack_into('>I', b, 0x1c, 0xc2339f3d); b[0x20:0x28] = b'Axo Neon'; struct.pack_into('>4I', b, 0x420, DOL, at, len(fst), len(fst)); struct.pack_into('>I', b, 0x458, 1)
    b[0x2440:0x244a] = b'2026/12/30'; struct.pack_into('>3I', b, 0x2450, 0x81200000, up(len(boot), 32), 0); b[0x2460:0x2460+len(boot)] = boot; b[DOL:DOL+len(dol)] = dol; b[at:at+len(fst)] = fst; open('build/demo.iso', 'wb').write(b+data+bytes(-len(data) % 2048)); print('disc:', (len(b)+len(data)) >> 20, 'MB')
if __name__ == '__main__': disc()
