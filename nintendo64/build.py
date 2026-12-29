"""python build.py: build/demo.z64, from src/ and build/assets.bin."""
import subprocess, os, sys
T = os.path.abspath('../tools/n64/tc').replace('\\', '/'); B = T+'/bin/mips64-elf-'
C = f'-march=vr4300 -mtune=vr4300 -mabi=o64 -I{T}/mips64-elf/include/newlib_overrides -I{T}/mips64-elf/include -include ktls.h -falign-functions=32 -ffunction-sections -fdata-sections -ffast-math -ftrapping-math -fno-associative-math -DN64 -DLIBDRAGON_PREVIEW=2 -O2 -Wall -std=gnu17 -Ibuild'.split()
L = f'-L{T}/mips64-elf/lib -ldragon -lm -ldragonsys -Tn64.ld --gc-sections --wrap __do_global_ctors'.split()
def build(sources, out, title, data=None, more=()):
    o = []
    for s in sources: o.append('build/'+os.path.basename(s)[:-2]+'.o'); subprocess.run([B+'gcc', *C, *more, '-c', s, '-o', o[-1]], check=True)
    e = f'build/{out}.elf'; subprocess.run([B+'g++', '-march=vr4300', '-mabi=o64', '-o', e, *o, '-lc', *['-Wl,'+x for x in L], f'-Wl,-Map=build/{out}.map'], check=True); subprocess.run([B+'strip', '-s', e, '-o', e+'.stripped'], check=True)
    linux = lambda p: '/mnt/'+os.path.abspath(p)[0].lower()+os.path.abspath(p)[2:].replace('\\', '/')
    subprocess.run(['wsl.exe', '--', linux('../tools/n64/host/n64tool'), '--title', title, '--toc', '--output', linux(f'build/{out}.z64'), '--align', '256', linux(e+'.stripped')]+([linux(data)] if data else []), check=True); print(out, os.path.getsize(f'build/{out}.z64')//1024, 'KB')
if __name__ == '__main__':
    if sys.argv[1:] == ['talk']: build(['src/main.c'], 'talk', 'Axo Neon', 'build/assets.bin', ['-DTALK'])
    elif sys.argv[1:]: build(sys.argv[2:], sys.argv[1], sys.argv[1])
    else: build(['src/main.c'], 'demo', 'Axo Neon', 'build/assets.bin')
