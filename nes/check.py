"""The running cartridge against gen/song.py: every register the song writes, in
order, and no picture that came too late."""
import subprocess, os, sys
sys.path.insert(0, 'gen'); import song
B = os.path.abspath('build').replace('\\', '/'); N = len(song.frames())
open('build/check.lua', 'w').write(f'''local n, o, over = 0, {{}}, 0
emu.addMemoryCallback(function(a, v) if n > 2 and #o < 400000 then o[#o+1] = string.format("%d %d %d", n, a-0x4000, v) end end, emu.callbackType.write, 0x4000, 0x400f)
emu.addEventCallback(function() n = n+1; over = math.max(over, emu.read(0x3d, emu.memType.nesInternalRam))
 if n == {N} then local f = io.open("{B}/check.txt", "w"); f:write(over, "\\n", table.concat(o, "\\n")); f:close(); emu.stop(0) end end, emu.eventType.endFrame)''')
subprocess.run(['../tools/mesen/Mesen.exe', '--testrunner', B+'/check.lua', B+'/demo.nes', '--timeout=600'], env={**os.environ, 'DOTNET_ROLL_FORWARD': 'Major'}, timeout=900)
over, *got = open('build/check.txt').read().split('\n'); got = [tuple(map(int, g.split())) for g in got if g]; want = [(k, q[1+2*i], q[2+2*i]) for k, q in enumerate(song.stream(song.frames())) for i in range(q[0])]
while got and got[0][1:] != want[0][1:]: got.pop(0)
n = min(len(got), len(want)); same = [g[1:] for g in got[:n]] == [w[1:] for w in want[:n]]; lag = {g[0]-w[0] for g, w in zip(got, want)}
print('late pictures', over, '| writes', n, 'of', len(want), 'the same' if same else 'DIFFERENT', '| frames behind', sorted(lag))
