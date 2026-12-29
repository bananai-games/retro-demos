"""Makes build/demo.neo, and build/aes.zip with a console program of our own for the emulator.
python build.py ; ART=1 finishes the pictures again, SOUND=1 the sounds (Blender's part: art/render.py)."""
if __name__ == '__main__':      # the search for palettes uses many processes
    import os, subprocess, struct, sys, zipfile, pickle, hashlib
    sys.path.insert(0, 'gen'); sys.path.insert(0, 'bios'); B = '../tools/sgdk/bin/'; os.makedirs('build', exist_ok=True); run = lambda *a: subprocess.run(a, check=True)
    if os.environ.get('ART'): [run(sys.executable, f'art/{n}.py') for n in ('paint', 'cast')]
    if os.environ.get('SOUND'): run(sys.executable, 'art/sounds.py')
    import scene, stage, shapes, song, zoom
    w = stage.crowd(); print('strips on a line, at most', max(w)[0], 'at', max(w)[1], '; strips in a picture', max(q[2] for q in w), '; tiles', len(stage.TILES))
    if max(w)[0] > 96: print('  past 96 at', [q[1] for q in w if q[0] > 96][::12])
    DATA = 0x4000; body, banks, where = stage.pack(DATA); open('build/shapes.h', 'w').write(shapes.header()); open('build/where.h', 'w').write(''.join(f'#define {k} {v if v < 32768 else hex(v)}\n' for k, v in where.items()))
    run(B+'gcc', '-B'+B, '-m68000', '-O2', '-fomit-frame-pointer', '-ffreestanding', '-fno-builtin', '-nostdlib', '-Wall', '-c', 'src/main.c', '-o', 'build/main.o')
    for n in ('boot', 'bios'): run(B+'gcc', '-B'+B, '-m68000', '-c', f'src/{n}.s', '-o', f'build/{n}.o')
    run(B+'ld', '-T', 'src/link.ld', '-o', 'build/demo.elf', 'build/boot.o', 'build/main.o', '../tools/sgdk/lib/libgcc.a'); run(B+'objcopy', '-O', 'binary', 'build/demo.elf', 'build/code.bin')
    run(B+'ld', '-Ttext', '0xc00000', '-e', '0xc00420', '-o', 'build/bios.elf', 'build/bios.o'); run(B+'objcopy', '-O', 'binary', 'build/bios.elf', 'build/bios.bin')
    Z = 'C:/Program Files/SDCC/bin/'; run(Z+'sdasz80', '-lo', 'build/sound.rel', 'src/sound.s'); run(Z+'sdldz80', '-i', 'build/sound.ihx', 'build/sound.rel')
    m = bytearray(32768)
    for l in open('build/sound.ihx'):
        b = bytes.fromhex(l[1:].strip())
        if b[3] == 0: at = b[1] << 8 | b[2]; m[at:at+b[0]] = b[4:4+b[0]]
    full = lambda b, n, v=0: bytes(b)+bytes([v])*(-len(b) % n); swap = lambda b: bytes(v for i in range(0, len(b), 2) for v in (b[i+1], b[i]))
    key = hashlib.md5(b''.join(open(f, 'rb').read() for f in ['gen/song.py']+sorted(__import__('glob').glob('assets/sounds/*.wav')))).hexdigest(); c = 'build/samples.bin'
    if os.path.exists(c) and pickle.load(open(c, 'rb'))[0] == key: _, V, at = pickle.load(open(c, 'rb'))
    else: V, at = song.samples(); pickle.dump((key, V, at), open(c, 'wb'))
    st = song.stream(song.frames(at)); M = full(m+st, 131072); assert len(M) <= 262144, len(M)
    code = open('build/code.bin', 'rb').read(); assert len(code) <= DATA, len(code); P = full(code+bytes(DATA-len(code))+body, 0x100000, 255); assert len(P) == 0x100000, len(P); P += full(banks, 0x100000, 255); assert len(P) <= 0x900000, len(P)
    C = full(b''.join(stage.TILES), 0x100000); S = full(stage.FIX, 131072)
    head = b'NEO\x01'+struct.pack('<6I', len(P), len(S), len(M), len(V), 0, len(C))+struct.pack('<4I', 2026, 0, 0, 0x7e01)+b'Axo Neon'.ljust(33, b'\0')+b'Bananai'.ljust(17, b'\0')
    open('build/demo.neo', 'wb').write(head.ljust(4096, b'\0')+swap(P)+S+M+V+C)
    bios = swap(full(open('build/bios.bin', 'rb').read(), 131072)); lo = bytes(int(v) for r in zoom.table() for v in r)
    with zipfile.ZipFile('build/aes.zip', 'w', zipfile.ZIP_DEFLATED) as z: [z.writestr(n, bios) for n in ('neo-epo.bin', 'neo-po.bin')]; z.writestr('000-lo.lo', lo+lo)
    print('program', len(code), '; its data', len(body)//1024, 'KB; lists', len(banks)//1024, 'KB; tiles', len(b''.join(stage.TILES))//1024, 'KB; samples', len(V)//1024, 'KB; song', len(st)//1024, 'KB; cartridge', os.path.getsize('build/demo.neo')//1024, 'KB')
