"""Runs the cartridge in Genesis Plus GX's core, without a window. python shoot.py
30 200 ... : those frames in build/shots.png. python shoot.py all 1344 : every frame
in build/f/ and what the console plays in build/film.wav."""
import ctypes as C, sys, os, wave, numpy as np
from PIL import Image
CORE = '../tools/gpgx/genesis_plus_gx_libretro.dll'
class Info(C.Structure): _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]
class Console:
    def __init__(s, rom):
        s.L = C.CDLL(os.path.abspath(CORE)); s.fmt = 0; s.pic = None; s.snd = []; V = C.c_void_p; s.dir = C.c_char_p(os.path.abspath('build').encode())
        def env(cmd, d):
            cmd &= 0xffff
            if cmd == 10: s.fmt = C.cast(d, C.POINTER(C.c_int))[0]; return True
            if cmd in (9, 31): C.cast(d, C.POINTER(C.c_char_p))[0] = s.dir; return True
            if cmd == 3: C.cast(d, C.POINTER(C.c_bool))[0] = True; return True
            return False
        def video(d, w, h, pitch):
            if d: s.pic = (C.string_at(d, pitch*h), w, h, pitch)
        def audio(d, n): s.snd.append(C.string_at(d, n*4)); return n
        T = [C.CFUNCTYPE(C.c_bool, C.c_uint, V)(env), C.CFUNCTYPE(None, V, C.c_uint, C.c_uint, C.c_size_t)(video), C.CFUNCTYPE(C.c_size_t, V, C.c_size_t)(audio), C.CFUNCTYPE(None, C.c_int16, C.c_int16)(lambda a, b: None), C.CFUNCTYPE(None)(lambda: None), C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)(lambda *a: 0)]; s.keep = T
        for n, f in zip(('environment', 'video_refresh', 'audio_sample_batch', 'audio_sample', 'input_poll', 'input_state'), T): getattr(s.L, 'retro_set_'+n)(f)
        s.L.retro_init(); b = open(rom, 'rb').read(); s.b = C.create_string_buffer(b, len(b)); i = Info(os.path.abspath(rom).encode(), C.cast(s.b, V), len(b), None); s.L.retro_load_game.restype = C.c_bool; assert s.L.retro_load_game(C.byref(i))
        s.L.retro_get_memory_data.restype = V; s.L.retro_get_memory_size.restype = C.c_size_t
    def run(s): s.L.retro_run()
    def image(s):
        d, w, h, p = s.pic
        if s.fmt == 2: a = np.frombuffer(d, '<u2').reshape(h, p//2)[:, :w].astype(int); r = np.dstack([(a >> 11)*255//31, (a >> 5 & 63)*255//63, (a & 31)*255//31])
        else: a = np.frombuffer(d, 'u1').reshape(h, p//4, 4)[:, :w]; r = a[..., 2::-1]
        return Image.fromarray(r.astype('uint8'))
    def ram(s, at, n=2): b = C.string_at(s.L.retro_get_memory_data(2), 65536); v = b[at:at+n]; return int.from_bytes(v, 'little')
if __name__ == '__main__':
    c = Console('build/scene.bin'); every = sys.argv[1] == 'all'; want = [] if every else [int(a) for a in sys.argv[1:]]; last = int(sys.argv[2]) if every else max(want); os.makedirs('build/f', exist_ok=True); got = []; slow = []; was = 0
    import re, subprocess; sym = {l.split()[-1]: int(l.split()[0], 16) for l in subprocess.run(['../tools/sgdk/bin/nm.exe', 'build/scene.elf'], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}; at = sym['late'] & 0xffff
    for n in range(1, last+1):
        c.run(); v = c.ram(at)
        if v != was: slow.append(n); was = v
        if every: c.image().save(f'build/f/{n:05d}.png', compress_level=1)
        elif n in want: got.append(c.image())
    s = b''.join(c.snd); w = wave.open('build/film.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(s); print(last, 'frames', len(s)/4/44100, 's of sound')
    print('late pictures', was, 'at', slow)
    if got:
        k = min(4, len(got)); w, h = got[0].size; o = Image.new('RGB', (k*w, -(-len(got)//k)*h)); [o.paste(p, (i % k*w, i//k*h)) for i, p in enumerate(got)]; o = o.resize((o.width*3//2, o.height*3//2), 0) if k < 4 else o; o.save('build/shots.png'); print(o.size)
