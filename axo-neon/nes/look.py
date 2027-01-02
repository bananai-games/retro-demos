"""The cartridge in Mesen, without a window: python look.py "60 120 a@200 r@230-300 2b@250 ..." rom
A number: that picture is kept, all side by side in build/look.png. key@from-to: held on the first
pad (2key: on the second); keys a b s(elect) t(start) u d l r. Needs Mesen 2.1.1 in ../../tools/mesen."""
import subprocess, sys, os, glob, re
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__))); B = os.path.abspath('build').replace('\\', '/'); rom = B+'/'+(sys.argv[2] if len(sys.argv) > 2 else 'axo-neon.nes')
K = dict(a='a', b='b', s='select', t='start', u='up', d='down', l='left', r='right'); want, keys = [], []
for w in sys.argv[1].split():
    if w.isdigit(): want.append(int(w)); continue
    k, t = w.split('@'); f, *e = t.split('-'); keys.append((int(k[0] == '2'), K[k[-1]], int(f), int(e[0]) if e else int(f)+3))
tag = str(os.getpid()); os.makedirs('build/f', exist_ok=True)
open(f'build/look{tag}.lua', 'w').write(f'''local n, want, keys = 0, {{{','.join(f'[{w}]=1' for w in want)}}}, {{{','.join('{%d,"%s",%d,%d}' % k for k in keys)}}}
local order, at = {{"a","b","select","start","up","down","left","right"}}, {{0,0}}
emu.addMemoryCallback(function(a,v) at[1]=0 at[2]=0 end, emu.callbackType.write, 0x4016)
emu.addMemoryCallback(function(a,v) local p=a-0x4016 at[p+1]=at[p+1]+1 local b=order[at[p+1]] for _,k in ipairs(keys) do if k[1]==p and k[2]==b and n>=k[3] and n<=k[4] then return 0x41 end end return 0x40 end, emu.callbackType.read, 0x4016, 0x4017)
emu.addEventCallback(function() n = n+1
 if want[n] then local f = io.open(string.format("{B}/f/{tag}_%05d.png", n), "wb"); f:write(emu.takeScreenshot()); f:close() end
 if n >= {max(want)} then emu.stop(0) end end, emu.eventType.endFrame)''')
subprocess.run(['../../tools/mesen/Mesen.exe', '--testrunner', f'{B}/look{tag}.lua', rom, '--timeout=50'], env={**os.environ, 'DOTNET_ROLL_FORWARD': 'Major'}, timeout=55)
F = sorted(glob.glob(f'build/f/{tag}_*.png')); im = [Image.open(f).convert('RGB') for f in F]; c = min(3, len(im)); w, h = im[0].size; o = Image.new('RGB', (c*w, -(-len(im)//c)*h))
for i, p in enumerate(im): o.paste(p, (i % c*w, i//c*h))
o = o.resize((o.width*2, o.height*2), 0); o.save(sys.argv[3] if len(sys.argv) > 3 else 'build/look.png'); print(o.size, len(im)); [os.remove(f) for f in F]; os.remove(f'build/look{tag}.lua')
