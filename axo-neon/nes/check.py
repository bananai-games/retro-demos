"""A recorded game of two on the cartridge and on this computer, tick by tick, and the time each picture took.
   python check.py <first cave> <seed> [ticks]"""
import subprocess, sys, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__))); cave, seed = sys.argv[1:3]; most = sys.argv[3] if len(sys.argv) > 3 else '7200'; T = f'build/check{cave}-{seed}'
BASH = os.environ.get('BASH_EXE', 'C:/Program Files/Git/bin/bash.exe'); first = '100' if cave == '-1' else cave
if not os.path.exists(T+'.moves'): print(subprocess.run(['wsl', 'bash', '-c', f'python3 ../caves/caves.py build/caves.c >/dev/null 2>&1; gcc -O2 -w -DPLAYERS=2 -I../core -o {T}.play ../core/play.c build/caves.c && {T}.play {cave} {seed} {T}.moves {most}'], capture_output=True, text=True))
pc = subprocess.run(['wsl', 'bash', '-c', f'gcc -O1 -w -DPLAYERS=2 -I../core -o {T}.pc check.c build/caves.c && {T}.pc {T}.moves {seed} {first}'], capture_output=True, text=True); print(pc.stderr[:500]); pc = pc.stdout.split('\n')[:-1]
r = subprocess.run([BASH, 'build.sh'], env={**os.environ, 'FILM': T+'.moves', 'SEED': seed, 'FROM': first, 'OUT': T+'.nes'}, capture_output=True, text=True); print(r.stdout[-60:], r.stderr[-1500:])
m = {g[2]: int(g[1], 16) for g in re.finditer(r'^\s+(?:C:\s+)?([0-9A-F]{8})\s+_(\w+)', open('build/axo-neon.map', errors='ignore').read(), re.M)}
h = open("../core/game.h").read(); FOES, BUBBLES = (int(re.search(n+r' = (\d+)', h)[1]) for n in ('FOES', 'BUBBLES'))
P, F, B = 17, 19, 18                # bytes of a Player, a Foe, a Bubble as the cartridge keeps them
W = os.getcwd().replace('\\', '/')+'/'+T
open(T+'.lua', 'w').write(f'''local M, n, fr, t0, used = emu.memType.nesMemory, 0, 0, 0, 0 local function b(a) return emu.read(a, M) end
local f = io.open("{W}.nes.txt", "w") local cyc = function() return emu.getState()["cpu.cycleCount"] end
emu.addEventCallback(function() fr = fr+1 end, emu.eventType.nmi)
emu.addMemoryCallback(function(a, v) used = cyc()-t0 end, emu.callbackType.exec, {m['wait_frame']})
emu.addEventCallback(function() t0 = cyc() end, emu.eventType.nmi)
local part, names = {{0,0,0,0,0,0}}, {{ {m['game_tick']}, {m['ears']}, {m['draw']}, {m['status']}, {m['lines']}, {m['wait_frame']} }}
for k, a in ipairs(names) do emu.addMemoryCallback(function() part[k] = cyc()-t0 end, emu.callbackType.exec, a) end
local first, was = true, -1
emu.addMemoryCallback(function(a, v) if v == was then return end was = v if first then first = false return end n = n+1
 f:write(string.format("%d %d %d %d", n, b({m['seed']})+256*b({m['seed']+1}), b({m['score']})+256*b({m['score']+1})+65536*b({m['score']+2}), b({m['cave_now']})))
 for k = 0, 1 do f:write(string.format(" P %d,%d,%d", b({m['both']}+k*{P}+PX), b({m['both']}+k*{P}+PY), b({m['left']}+k))) end
 for k = 0, {FOES-1} do local x = {m['foes']}+k*{F} f:write(string.format(" %d,%d,%d", b(x), b(x+1), b(x+2))) end
 for k = 0, {BUBBLES-1} do local x = {m['bubbles']}+k*{B} f:write(string.format(" %d,%d,%d", b(x), b(x+1), b(x+2))) end
 f:write(string.format(" | %d %d %d ", fr, used, cyc()-t0)..table.concat(part, " ").."\\n")
 if n >= {len(pc)} then f:close() emu.stop(0) end end, emu.callbackType.write, {m['ticks']})'''.replace('PX', '8').replace('PY', '9'))
subprocess.run(['../../tools/mesen/Mesen.exe', '--testrunner', W+'.lua', W+'.nes', '--timeout=100'], env={**os.environ, 'DOTNET_ROLL_FORWARD': 'Major'}, timeout=110)
L = [l.split(' | ') for l in open(T+'.nes.txt').read().split('\n')[:-1]]; print(len(pc), len(L))
for i, (x, y) in enumerate(zip(pc, L)):
    if x != y[0]: print('differs at', i+1, '\n'+x, '\n'+y[0]); break
else: print('the same to the end:', pc[-1][:60])
Q = [tuple(map(int, l[1].split())) for l in L]; gone = [q[0]-p[0] for p, q in zip(Q, Q[1:])]; late = [i for i, g in enumerate(gone) if g > 1]; work = sorted(u[1] for u in Q if u[1] < 90000)
print('pictures of more than one:', len(late), 'of', len(gone), late[:12]); print('cycles of 29780: mean', sum(work)//len(work), 'p99', work[len(work)*99//100], 'most', work[-1])
W = [u for u in Q if u[1] < 90000]; n = len(W); print('begins at, mean (tick, ears, draw, status, lines, end):', *[sum(u[3+k] for u in W)//n for k in range(6)])
D = [u[5] for u in W]; top = sorted(W, key=lambda u: -u[1])[:5]; print('the longest:', *[u[3:] for u in top])
