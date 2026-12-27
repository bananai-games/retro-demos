"""The code and the banks into build/demo.nes. A loop that waits must not cross a
page (the console takes a cycle more): the listing is searched for those."""
import re
code = bytearray(b'\xff'*16384); top = 0
for l in open('build/demo.ihx'):
    b = bytes.fromhex(l.strip()[1:]); n, a, t = b[0], b[1] << 8 | b[2], b[3]
    if t == 0:
        code[a-0xc000:a-0xc000+n] = b[4:4+n]
        if a < 0xfff0: top = max(top, a+n)
for a in range(0x200, top-0xc000-3):       # dex / bne -3: the waits
    if code[a:a+3] == b'\xca\xd0\xfd': assert (a+3) >> 8 == a >> 8, ('a wait crosses a page', hex(a+0xc000))
prg = open('build/banks.bin', 'rb').read()+bytes(code); chars = open('build/chr.bin', 'rb').read(); assert len(prg) == 524288 and len(chars) == 262144
open('build/demo.nes', 'wb').write(b'NES\x1a'+bytes([32, 32, 0x41, 0])+bytes(8)+prg+chars); print('build/demo.nes, code to', hex(top))
