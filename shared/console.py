"""Runs a cartridge in a libretro core, without a window: every picture and all the sound."""
import ctypes as C, os, wave, numpy as np
from PIL import Image
class Info(C.Structure): _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]
class Geo(C.Structure): _fields_ = [('bw', C.c_uint), ('bh', C.c_uint), ('mw', C.c_uint), ('mh', C.c_uint), ('aspect', C.c_float), ('fps', C.c_double), ('rate', C.c_double)]
class Console:
    def __init__(s, core, rom, options={}):
        s.L = C.CDLL(os.path.abspath(core)); s.fmt = 0; s.pic = None; s.snd = []; V = C.c_void_p; s.dir = C.c_char_p(os.path.abspath('build').encode()); s.opt = {k.encode(): C.c_char_p(v.encode()) for k, v in options.items()}; s.log = []
        class Var(C.Structure): _fields_ = [('key', C.c_char_p), ('value', C.c_char_p)]
        def env(cmd, d):
            cmd &= 0xffff
            if cmd == 10: s.fmt = C.cast(d, C.POINTER(C.c_int))[0]; return True
            if cmd in (9, 31): C.cast(d, C.POINTER(C.c_char_p))[0] = s.dir; return True
            if cmd == 3: C.cast(d, C.POINTER(C.c_bool))[0] = True; return True
            if cmd == 15:
                v = C.cast(d, C.POINTER(Var))[0]
                if v.key in s.opt: C.cast(d, C.POINTER(Var))[0].value = s.opt[v.key]; return True
            return False
        def video(d, w, h, pitch):
            if d: s.pic = (C.string_at(d, pitch*h), w, h, pitch)
        def audio(d, n): s.snd.append(C.string_at(d, n*4)); return n
        def one(l, r): s.snd.append(int(l).to_bytes(2, 'little', signed=True)+int(r).to_bytes(2, 'little', signed=True))
        T = [C.CFUNCTYPE(C.c_bool, C.c_uint, V)(env), C.CFUNCTYPE(None, V, C.c_uint, C.c_uint, C.c_size_t)(video), C.CFUNCTYPE(C.c_size_t, V, C.c_size_t)(audio), C.CFUNCTYPE(None, C.c_int16, C.c_int16)(one), C.CFUNCTYPE(None)(lambda: None), C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)(lambda *a: 0)]; s.keep = T
        for n, f in zip(('environment', 'video_refresh', 'audio_sample_batch', 'audio_sample', 'input_poll', 'input_state'), T): getattr(s.L, 'retro_set_'+n)(f)
        s.L.retro_init(); b = open(rom, 'rb').read(); s.b = C.create_string_buffer(b, len(b)); i = Info(os.path.abspath(rom).encode(), C.cast(s.b, V), len(b), None); s.L.retro_load_game.restype = C.c_bool; assert s.L.retro_load_game(C.byref(i))
        s.L.retro_get_memory_data.restype = V; s.L.retro_get_memory_size.restype = C.c_size_t; g = Geo(); s.L.retro_get_system_av_info(C.byref(g)); s.rate, s.fps = g.rate, g.fps
    def run(s): s.L.retro_run()
    def image(s):
        d, w, h, p = s.pic
        if s.fmt == 2: a = np.frombuffer(d, '<u2').reshape(h, p//2)[:, :w].astype(int); r = np.dstack([(a >> 11)*255//31, (a >> 5 & 63)*255//63, (a & 31)*255//31])
        elif s.fmt == 0: a = np.frombuffer(d, '<u2').reshape(h, p//2)[:, :w].astype(int); r = np.dstack([(a >> 10 & 31)*255//31, (a >> 5 & 31)*255//31, (a & 31)*255//31])
        else: a = np.frombuffer(d, 'u1').reshape(h, p//4, 4)[:, :w]; r = a[..., 2::-1]
        return Image.fromarray(r.astype('uint8'))
    def ram(s, at=0, n=None): return C.string_at(s.L.retro_get_memory_data(2)+at, n or s.L.retro_get_memory_size(2)-at)
    def sound(s, path): w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(round(s.rate)); w.writeframes(b''.join(s.snd)); w.close()
def sheet(P, path, cols=4, k=1):
    w, h = P[0].size; cols = min(cols, len(P)); o = Image.new('RGB', (cols*w, -(-len(P)//cols)*h)); [o.paste(p.resize((w, h)), (i % cols*w, i//cols*h)) for i, p in enumerate(P)]
    if k != 1: o = o.resize((int(o.width*k), int(o.height*k)), 0 if k > 1 else Image.LANCZOS)
    o.save(path); return o.size
