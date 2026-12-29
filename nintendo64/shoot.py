"""python shoot.py 100 200 b4.5: those pictures of the demo, in build/shots.png; "b4.5" is bar 4.5.
The emulator, ares, has no way to be asked for a picture: it runs in its window, silent, and this reads its memory from
outside. The demo helps (struct Link in src/main.c): asked for a picture, it draws that one and says where it is."""
import atexit, ctypes as C, os, subprocess, sys, time, struct, numpy as np
from ctypes import wintypes as T
sys.path.insert(0, '../shared')
from console import sheet
from PIL import Image
ARES, MAGIC = '../tools/n64/ares/ares-v148/ares.exe', b'AXO\x01LINK\x02NEON\x0364'
K = C.WinDLL('kernel32', use_last_error=True)
class Region(C.Structure): _fields_ = [('base', C.c_void_p), ('alloc', C.c_void_p), ('ap', T.DWORD), ('part', T.WORD), ('size', C.c_size_t), ('state', T.DWORD), ('protect', T.DWORD), ('type', T.DWORD)]
def edges(a):
    """What the video chip does on the way to the television: a point that a solid covers only in part (the top bits of
    the fourth byte say how much) takes the rest from its neighbours, the second highest and the second lowest of them."""
    c, p = (a[..., 3] >> 5).astype(int), a[..., :3].astype(int); q = np.pad(p, ((1, 1), (2, 2), (0, 0)), 'edge'); full = np.pad(c == 7, ((1, 1), (2, 2)), 'edge'); H, W = c.shape; N = []
    for y, x in ((0, 1), (0, 3), (1, 0), (1, 4), (2, 1), (2, 3)): N.append(np.where(full[y:y+H, x:x+W, None], q[y:y+H, x:x+W], p))
    s = np.sort(np.stack([p]+N), 0); return np.clip(p+(s[1]+s[-2]-2*p)*(7-c[..., None])//8, 0, 255).astype('u1')
class Ares:
    """Link, in words: magic (4), what is asked (0 play on, n+1 picture n), what is ready (the same), where it is, words for the measures."""
    def __init__(s, rom='build/demo.z64'):
        V = {'Audio/Driver': 'None', 'Audio/Blocking': 'false', 'Audio/Mute': 'true', 'Video/Blocking': 'false', 'Input/Defocus': 'Allow', 'General/HomebrewMode': 'true', 'General/NoFilePrompt': 'true', 'Video/WindowWidth': '320', 'Video/WindowHeight': '240'}
        s.p = subprocess.Popen([os.path.abspath(ARES), '--no-file-prompt', '--settings-file', os.path.abspath('build/ares.bml'), *sum((['--setting', f'{k}={v}'] for k, v in V.items()), []), '--system', 'Nintendo 64', os.path.abspath(rom)], stdout=open('build/ares.log', 'w'), stderr=subprocess.STDOUT)
        atexit.register(s.p.kill); s.h = C.c_void_p(int(s.p._handle)); t = time.time(); s.at = None
        while s.at is None:
            time.sleep(.5)
            if s.p.poll() is not None: raise SystemExit('ares has ended')
            if time.time()-t > 25: s.close(); raise SystemExit('the demo was not found in memory')
            s.find()
    def find(s):
        a = 0; r = Region(); pat = [(MAGIC, 0), (b''.join(MAGIC[i:i+4][::-1] for i in range(0, 16, 4)), 1)]
        while K.VirtualQueryEx(s.h, C.c_void_p(a), C.byref(r), C.sizeof(r)):
            if r.state == 0x1000 and r.protect & 0xff == 4 and 0x400000 <= r.size < 0x20000000:
                m = s.raw(a, r.size)
                for q, swap in pat:
                    k = m.find(q) if m else -1
                    while k >= 0:
                        base = a+k-struct.unpack('<I' if swap else '>I', m[k+32:k+36])[0]      # it says its own address, too
                        if base < a+k < base+0x800000 and s.raw(base, 16): s.at, s.swap, s.base = a+k, swap, base; return
                        k = m.find(q, k+1)
            a += r.size
    def raw(s, a, n): b = C.create_string_buffer(n); g = C.c_size_t(); return b.raw if K.ReadProcessMemory(s.h, C.c_void_p(a), b, C.c_size_t(n), C.byref(g)) else b''
    def ram(s, a, n):
        """n bytes of the console's memory, in its own order."""
        a &= 0x7fffff; b = s.raw(s.base+(a & ~3), (n+(a & 3)+3) & ~3); b = np.frombuffer(b, '<u4').byteswap().tobytes() if s.swap else b; return b[a & 3:(a & 3)+n]
    def word(s, k): return struct.unpack('<I' if s.swap else '>I', s.raw(s.at+k*4, 4))[0]
    def ask(s, v): b = struct.pack('<I' if s.swap else '>I', v); assert K.WriteProcessMemory(s.h, C.c_void_p(s.at+16), b, C.c_size_t(4), None)
    def picture(s, n):
        s.ask(n+1); t = time.time()
        while s.word(5) != n+1:
            time.sleep(.0005)
            if time.time()-t > 10 or s.p.poll() is not None: s.close(); raise SystemExit(f'picture {n} does not come')
        a = np.frombuffer(s.ram(s.word(6), 320*240*4), 'u1').reshape(240, 320, 4); return Image.fromarray(edges(a))
    def close(s): s.p.kill(); s.p.wait()
if __name__ == '__main__':
    W = sorted(round(float(a[1:])*56) if a[0] == 'b' else int(a) for a in sys.argv[1:]); c = Ares(); P = [c.picture(w) for w in W]; c.close(); sheet(P, 'build/shots.png', 4); print(len(P), 'pictures')
