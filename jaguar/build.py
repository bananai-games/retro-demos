"""python build.py: build/demo.j64, from the sources and the assets. `python build.py hues` makes the
cartridge gen/hues.py measures the machine's hues with."""
import os, subprocess, sys
B = os.path.abspath('../tools/sgdk/bin')
# Where things are in the machine's memory: one list for the two processors' languages.
WHERE = dict(PARAM=0x4000, DONE=0x4030, HUES=0x4100, NODES=0x1C0000, CORNERS=0x1D8000, OBJECTS=0x10000, BESIDE=0x15000, LISTS=0x12000, MODELS=0x18000, SCREENS=0x170000, ECHO=0x168000, BACKDROP=0x14E000)
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True, errors='replace')
    if r.returncode or 'rror' in r.stderr+r.stdout: sys.exit(' '.join(a[:1])+'\n'+r.stdout[-3000:]+r.stderr[-3000:])
    if r.stderr.strip(): print(r.stderr.strip()[:1500])
def cc(src, out, *more): run(B+'/gcc.exe', '-B', B+'/', '-m68000', '-O2', '-fomit-frame-pointer', '-fno-builtin', '-ffreestanding', '-Wall', '-Wno-main', '-Ibuild', *more, '-c', src, '-o', out)
def build(main='src/main.c', out='build/demo'):
    os.makedirs('build', exist_ok=True)
    open('build/where.inc', 'w').write(''.join(f'{k}\t.equ ${v:X}\n' for k, v in WHERE.items()))
    open('build/where.h', 'w').write(''.join(f'#define {k} 0x{v:X}UL\n' for k, v in WHERE.items()))
    for n in ('gpu', 'dsp'):
        run('../tools/rmac/rmac.exe', '-fr', f'src/{n}.s', '-o', f'build/{n}.bin')
    print('gpu', os.path.getsize('build/gpu.bin'), 'of 3072, dsp', os.path.getsize('build/dsp.bin'), 'of 8192 bytes')
    cc(main, 'build/main.o'); cc('src/boot.s', 'build/boot.o', '-x', 'assembler')
    run(B+'/ld.exe', '-T', 'src/link.ld', '-Map', 'build/demo.map', 'build/boot.o', 'build/main.o', '../tools/sgdk/lib/libgcc.a', '-o', out+'.elf')
    run(B+'/objcopy.exe', '-O', 'binary', '--pad-to', '0x802000', '--gap-fill', '0', out+'.elf', out+'.j64')
    b = open(out+'.j64', 'rb').read(); n = 1 << 20
    while n < len(b): n *= 2
    open(out+'.j64', 'wb').write(b+bytes(n-len(b))); assert int(open('build/demo.map').read().split('_bss_end = .')[0].split()[-1], 16) < WHERE['OBJECTS']; print(out+'.j64', len(b)//1024, 'KB of', n//1024)
if __name__ == '__main__': build(*(('src/hues.c', 'build/hues') if sys.argv[1:] == ['hues'] else ()))
