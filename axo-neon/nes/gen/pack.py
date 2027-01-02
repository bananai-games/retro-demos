"""What the linker made and the banks of gen/data.py, in build/axo-neon.nes: 64 KB of program, 32 of pictures."""
import sys, re
code = bytearray(b'\xff'*65536); top = {}
for l in open('build/axo-neon.ihx'):
    b = bytes.fromhex(l.strip()[1:]); n, a, t = b[0], b[1] << 8 | b[2], b[3]
    if t == 0 and n: assert a >= 0x8000, hex(a); k = a-0x8000+(0 if a < 0xC000 else 0x8000); code[k:k+n] = b[4:4+n]; h = a >> 14; top[h] = max(top.get(h, 0), a+n if a < 0xFFFA else 0)
for n in (2, 3, 4, 5): code[n*8192:n*8192+8192] = open(f'build/bank{n}.bin', 'rb').read()
zp = re.search(r'^ZP_start +([0-9A-F]{8}) +([0-9A-F]{8})', open('build/axo-neon.map', errors='ignore').read(), re.M); end = int(zp[1], 16)+int(zp[2], 16); assert end <= 0xF5, f'the zero page goes {end-0xF5} bytes over the shared ones: less room for game.c in build.sh'
chars = open('build/chr.bin', 'rb').read(); print('rules to', hex(top[2]), 'the rest to', hex(top[3])); assert top[2] <= 0xC000 and top[3] <= 0xFFFA
# NES 2.0: mapper 4, 8 KB of memory in the cartridge, without a battery
open(sys.argv[1] if len(sys.argv) > 1 else 'build/axo-neon.nes', 'wb').write(b'NES\x1a'+bytes([len(code)//16384, len(chars)//8192, 0x40, 0x08, 0, 0, 7, 0, 0, 0, 0, 1])+bytes(code)+chars)
