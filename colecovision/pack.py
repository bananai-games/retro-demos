"""The linker's file to a cartridge of eight banks: the last is always at 0x8000."""
size = 16384; rom = bytearray(b'\xff'*size*8); top = [0]*8; hi = 0
for l in open('build/demo.ihx'):
    n, a, t = int(l[1:3], 16), int(l[3:7], 16), int(l[7:9], 16); d = bytes.fromhex(l[9:9+n*2])
    if t == 4: hi = int.from_bytes(d, 'big')
    if t or not n: continue
    k = hi-1 if hi else 7; o = a-(0xC000 if hi else 0x8000); assert 0 <= o and o+n <= size-(0 if k == 7 else 64), (hi, hex(a), n)
    rom[k*size+o:k*size+o+n] = d; top[k] = max(top[k], o+n)
open('build/demo.col', 'wb').write(rom)
ram = [int(l.split()[0], 16) for l in open('build/demo.map') if '  _' in l and l.split()[0].startswith('00007')]
print('banks', top, 'ram', max(ram)-0x7000 if ram else '?')
b = bytearray(b'\xff'*8192); b[0:8] = bytes.fromhex('f331b9732a0a80e9'); b[0x38:0x3b] = bytes.fromhex('c31e80'); b[0x66:0x69] = bytes.fromhex('c32180')
open('build/bios.rom', 'wb').write(b)
