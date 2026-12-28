"""python build.py [scene names]: assets into build/demo.sfc; with names, only those scenes."""
import sys, os, subprocess, importlib, time; sys.path.insert(0, 'gen')
import snes, song; from snes import *
PLAN = [('sign', 12), ('flight', 14), ('abyss', 14), ('valley', 14), ('solids', 14), ('end', 14)]
def main():
    t0 = time.time(); want = sys.argv[1:]; snes.MAKE = {'shows': Shows(), 'loads': Loads()}; rows = []; defs = {}
    snd, bars = song.build(); at = put(None, snd); defs.update(SOUND=at, SOUND_LEN=len(snd), SOUND_AT=0x200)
    for name, n in PLAN:
        if want and name not in want or not os.path.exists(f'gen/{name}.py'): continue
        d = importlib.import_module(name)
        d.MAKE = snes.MAKE; q = d.make(n*112); defs.update(q.get('defs', {})); s = put(None, q['script'].done()); a = q['rec']
        rows.append(f"dl ${s:06X},${a:06X} : dw {q['n']} : db {q['size']},${q['hdma']:02X} : dw {q['hook']},{q.get('body', 'rest')},0"); print(name, len(blob)//1024, 'KB', round(time.time()-t0, 1), 's')
    shows = put(None, b''.join(snes.MAKE['shows'].dir)); loads = put(None, b''.join(snes.MAKE['loads'].dir)); defs.update(SHOWS=shows, LOADS=loads, COUNT=len(rows), FIRST=0, SCENES='scenes')
    import re
    for f in ('scenes', 'fx'):
        for k in re.findall(r'!([A-Z][A-Z0-9_]+)', open(f'src/{f}.asm').read()): defs.setdefault(k, 0)      # a scene left out
    os.makedirs('build', exist_ok=True); open('build/data.asm', 'w').write(''.join(f'!{k} = {v if isinstance(v, str) else "$%06X" % v if v > 65535 else v}\n' for k, v in defs.items())); open('build/scenes.asm', 'w').write('scenes:\n'+''.join('\t'+r+'\n' for r in rows))
    if os.path.exists('build/code.sfc'): os.remove('build/code.sfc')
    r = subprocess.run(['../tools/asar/asar.exe', '--no-title-check', '--fix-checksum=off', '--symbols=wla', 'src/main.asm', 'build/code.sfc'], capture_output=True, text=True)
    if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
    c = open('build/code.sfc', 'rb').read(); rom = bytearray(c+bytes(65536-len(c))+blob); assert len(rom) <= 1 << 21, len(rom); rom += bytes((1 << 21)-len(rom)); rom[0x7fdc:0x7fe0] = b'\xff\xff\0\0'; k = sum(rom) & 0xffff; rom[0x7fdc:0x7fe0] = (k ^ 0xffff).to_bytes(2, 'little')+k.to_bytes(2, 'little'); open('build/demo.sfc', 'wb').write(rom); print('cartridge', (65536+len(blob))//1024, 'KB used,', len(rows), 'scenes', r.stdout.strip())
main()
