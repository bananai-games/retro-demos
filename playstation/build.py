"""python build.py [scene]: assets into build/demo.exe; with a number from 0 to 5, that scene alone."""
import sys, os, subprocess; sys.path.insert(0, 'gen'); import data, song
P = os.path.abspath('../tools/psn00b/PSn00bSDK-0.24-win32').replace('\\', '/'); only = sys.argv[1] if len(sys.argv) > 1 else '-1'
def run(*a): r = subprocess.run(a, capture_output=True, text=True); r.returncode and sys.exit(r.stdout+r.stderr); print(r.stderr, end='')
data.build(); song.build(); data.write()
libs = [f'-lpsx{l}_exe_nogprel' for l in ('gpu', 'gte', 'etc', 'api', 'spu')]+['-lc_exe_nogprel', '-lgcc']
run(P+'/bin/mipsel-none-elf-gcc.exe', *'-O2 -G0 -Wall -Wno-unused -Wno-misleading-indentation -ffreestanding -fno-builtin -nostdlib -msoft-float -march=r3000 -mabi=32 -mno-abicalls -fno-pic -mno-gpopt -static -fno-strict-aliasing'.split(), f'-DONLY={only}', '-I'+P+'/include/libpsn00b', '-Ibuild', '-Isrc', '-T'+P+'/lib/libpsn00b/ldscripts/exe.ld', 'src/main.c', 'src/engine.c', 'src/sound.c', 'src/scenes.c', 'build/data.s', '-L'+P+'/lib/libpsn00b/release', '-Wl,--start-group', *libs, '-Wl,--end-group', '-Wl,-Map=build/demo.map', '-o', 'build/demo.elf')
run(P+'/bin/elf2x.exe', '-q', 'build/demo.elf', 'build/demo.exe'); print('build/demo.exe', os.path.getsize('build/demo.exe')//1024, 'KB')
