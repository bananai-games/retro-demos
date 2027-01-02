"""The linker's file and the seven banks to a cartridge: the last 16 KB are always at 0x8000."""
size = 16384; more = {3: 0, 6: 0}; hi = 7; rom = bytearray(b'\xff'*size*8); top = 0
for k in range(7): d = open(f'build/bank{k}.bin', 'rb').read(); rom[k*size:k*size+len(d)] = d
for l in open('build/axo-neon.ihx'):
    n, a, t = int(l[1:3], 16), int(l[3:7], 16), int(l[7:9], 16)
    if t == 4: hi = int(l[9:13], 16) or 7
    if t or not n: continue
    if hi != 7: o = a-0xC000; assert o+n <= size-64, (hi, hex(a)); rom[hi*size+o:hi*size+o+n] = bytes.fromhex(l[9:9+n*2]); more[hi] = max(more[hi], o+n); continue
    o = a-0x8000; assert 0 <= o and o+n <= size, hex(a); rom[7*size+o:7*size+o+n] = bytes.fromhex(l[9:9+n*2]); top = max(top, o+n)
open('build/axo-neon.col', 'wb').write(rom); print('code:', top, 'of', size, 'and the banks to', more, 'of', size-64)
# Not Coleco's: di / ld sp,73B9 / ld hl,(800A) / jp (hl), and the interrupts sent to the cartridge.
b = bytearray(b'\xff'*8192); b[0:8] = bytes.fromhex('f331b9732a0a80e9'); b[0x38:0x3b] = bytes.fromhex('c31e80'); b[0x66:0x69] = bytes.fromhex('c32180')
open('build/bios.rom', 'wb').write(b)
