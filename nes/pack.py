code = bytearray(b'\xff'*16384); top = 0
for l in open('build/scene.ihx'):
    b = bytes.fromhex(l.strip()[1:]); n, a, t = b[0], b[1] << 8 | b[2], b[3]
    if t == 0:
        code[a-0xc000:a-0xc000+n] = b[4:4+n]
        if a < 0xfff0: top = max(top, a+n)
prg = open('build/banks.bin', 'rb').read()+bytes(code); chars = open('build/chr.bin', 'rb').read(); assert len(prg) == 65536 and len(chars) == 32768
open('build/scene.nes', 'wb').write(b'NES\x1a'+bytes([4, 4, 0x41, 0])+bytes(8)+prg+chars); print('build/scene.nes, code to', hex(top))
