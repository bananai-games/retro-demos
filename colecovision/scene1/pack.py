def rom(ihx, start, size, out):
    b = bytearray(b'\xff'*size); top = 0
    for l in open(ihx):
        n, a, t = int(l[1:3], 16), int(l[3:7], 16), int(l[7:9], 16)
        if t: continue
        assert start <= a and a+n <= start+size, hex(a)
        b[a-start:a-start+n] = bytes.fromhex(l[9:9+n*2]); top = max(top, a+n-start)
    open(out, 'wb').write(b); print(out, top, 'of', size)
rom('build/demo.ihx', 0x8000, 32768, 'build/demo.col')
# Not Coleco's: di / ld sp,73B9 / ld hl,(800A) / jp (hl), and the interrupts sent to the cartridge.
b = bytearray(b'\xff'*8192); b[0:8] = bytes.fromhex('f331b9732a0a80e9'); b[0x38:0x3b] = bytes.fromhex('c31e80'); b[0x66:0x69] = bytes.fromhex('c32180')
open('build/bios.rom', 'wb').write(b)
