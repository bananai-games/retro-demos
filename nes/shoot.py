"""Runs the cartridge in Mesen without a window. python shoot.py 30 200 ... : those
frames side by side in build/shots.png. python shoot.py all : every frame, in build/f/."""
import subprocess, sys, os, glob
from PIL import Image
B = os.path.abspath('build').replace('\\', '/'); every = sys.argv[1] == 'all'; want = [] if every else [int(a) for a in sys.argv[1:]]
os.makedirs('build/f', exist_ok=True); [os.remove(f) for f in glob.glob('build/f/*.png')]; last = int(sys.argv[2]) if every else max(want)
open('build/shoot.lua', 'w').write(f'''local n, want = 0, {{{','.join(f'[{w}]=1' for w in want)}}}
emu.addEventCallback(function() n = n+1
 if {'true' if every else 'want[n]'} then local f = io.open(string.format("{B}/f/%05d.png", n), "wb"); f:write(emu.takeScreenshot()); f:close() end
 if n >= {last} then emu.stop(0) end end, emu.eventType.endFrame)''')
subprocess.run(['../tools/mesen/Mesen.exe', '--testrunner', B+'/shoot.lua', B+'/scene.nes', '--timeout=600'], env={**os.environ, 'DOTNET_ROLL_FORWARD': 'Major'}, timeout=900)
if want:
    im = [Image.open(f).convert('RGB') for f in sorted(glob.glob('build/f/*.png'))]; c = min(4, len(im)); w, h = im[0].size; o = Image.new('RGB', (c*w, -(-len(im)//c)*h))
    for i, p in enumerate(im): o.paste(p, (i % c*w, i//c*h))
    o = o.resize((o.width*3//2, o.height*3//2), 0) if c > 2 else o.resize((o.width*3, o.height*3), 0); o.save('build/shots.png'); print(o.size)
