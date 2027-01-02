"""What the cartridge shows and plays, as build/film.mp4: python film.py rom pictures [out].
The pictures are Mesen's; the sound is made here from what the game wrote to the sound chip,
at every picture: near enough to judge the tunes, not a recording. FFMPEG says where ffmpeg is."""
import subprocess, sys, os, shutil, wave, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); B = os.path.abspath('build').replace('\\', '/'); rom, n = sys.argv[1], int(sys.argv[2]); out = sys.argv[3] if len(sys.argv) > 3 else 'build/film.mp4'
D = f'{B}/film-pictures'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
open(B+'/film.lua', 'w').write(f'''local n, w, r, hit = 0, io.open("{B}/film.apu", "w"), {{}}, 0 for k = 0, 21 do r[k] = 0 end
emu.addMemoryCallback(function(a, v) r[a-0x4000] = v end, emu.callbackType.write, 0x4000, 0x4013)
emu.addEventCallback(function() n = n+1 local f = io.open(string.format("{D}/%05d.png", n), "wb") f:write(emu.takeScreenshot()) f:close()
 w:write(table.concat(r, " ", 0, 15).."\\n") if n >= {n} then w:close() emu.stop(0) end end, emu.eventType.endFrame)''')
subprocess.run(['../../tools/mesen/Mesen.exe', '--testrunner', B+'/film.lua', os.path.abspath(rom), '--timeout=100'], env={**os.environ, 'DOTNET_ROLL_FORWARD': 'Major'}, timeout=110)
P = sorted(os.listdir(D)); good = next(p for p in P if os.path.getsize(f'{D}/{p}'))          # Mesen's first is empty, and ffmpeg would leave out them all
for p in P:
    if p < good: shutil.copy(f'{D}/{good}', f'{D}/{p}')
R = np.array([list(map(int, l.split())) for l in open(B+'/film.apu')]); HZ, FPS, CPU = 48000, 60.0988, 1789773; at = np.minimum((np.arange(int(len(R)/FPS*HZ))*FPS/HZ).astype(int), len(R)-1)
def turns(f): return np.cumsum(f[at]/HZ) % 1
mix = np.zeros(len(at))
for c in (0, 4):
    p = (R[:, c+2] | (R[:, c+3] & 7) << 8)+1; d = np.array([.125, .25, .5, .75])[R[:, c] >> 6]; mix += ((turns(CPU/16/p) < d[at])-d[at])*(R[:, c] & 15)[at]*(p > 8)[at]*.0076
p = (R[:, 10] | (R[:, 11] & 7) << 8)+1; mix += (np.abs(turns(CPU/32/p)*2-1)*15-7.5)*((R[:, 8] & 127) > 0)[at]*(p > 2)[at]*.0085
q = np.array([4, 8, 16, 32, 64, 96, 128, 160, 202, 254, 380, 508, 762, 1016, 2034, 4068])[R[:, 14] & 15]; r = np.random.default_rng(1).integers(0, 2, 1 << 20)-.5
mix += r[np.cumsum(CPU/q[at]/HZ).astype(np.int64) % len(r)]*(R[:, 12] & 15)[at]*.0049*1.6
w = wave.open(B+'/film.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(HZ); w.writeframes((np.clip(mix*1.8, -1, 1)*32000).astype('<i2').tobytes()); w.close(); print('sound: loudest', round(float(abs(mix).max()), 2), 'mean', round(float((mix**2).mean()**.5), 3))
subprocess.run([os.environ.get('FFMPEG', 'ffmpeg'), '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', D+'/%05d.png', '-i', B+'/film.wav', '-vf', 'scale=iw*4:ih*4:flags=neighbor,scale=1234:1080:flags=lanczos,pad=1920:1080:343:0,setsar=1', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
t = subprocess.run([os.environ.get('FFMPEG', 'ffmpeg'), '-i', out], capture_output=True, text=True).stderr; assert 'Video: h264' in t and 'Audio: aac' in t, t
shutil.rmtree(D); print(os.path.getsize(out)//1000, 'KB')
