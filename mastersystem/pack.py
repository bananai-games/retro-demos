"""The linker's file and the banks of data to a cartridge of 512 KB."""
import re
rom = bytearray(b'\xff'*0x80000); top = 0
for l in open('build/demo.ihx'):
    n, a, t = int(l[1:3], 16), int(l[3:7], 16), int(l[7:9], 16)
    if t or not n: continue
    rom[a:a+n] = bytes.fromhex(l[9:9+n*2]); top = max(top, a+n)
assert top <= 0x7FF0, hex(top)
d = open('build/data.bin', 'rb').read(); assert len(d) <= 0x78000, len(d)//16384+2; rom[0x8000:0x8000+len(d)] = d
# what an export console looks for before it starts a cartridge: a mark and a sum of the first 32 KB
rom[0x7FF0:0x8000] = b'TMR SEGA\0\0\0\0\0\0\0\x4C'; s = sum(rom[:0x7FF0]) & 0xFFFF; rom[0x7FFA:0x7FFC] = s.to_bytes(2, 'little')
open('build/demo.sms', 'wb').write(rom); m = open('build/demo.map').read()
sy = {n: int(a, 16) for a, n in re.findall(r'([0-9A-F]{8})\s+(_\w+)\s', m)}
print('code to', hex(top), 'zoom ends before', hex(sy['_raster2']), 'ram to', hex(max(v for v in sy.values() if 0xC400 <= v < 0xDFF0)), 'banks', len(d)//16384+2); assert sy['_raster2'] < 0x4000
