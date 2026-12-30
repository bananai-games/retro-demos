"""Flycast's core, driven without a window: it draws with OpenGL, so it is given a hidden window's context and a picture of
640 by 480 to draw in, read back after each sixtieth of a second. Its memory is the console's: `talk` in src/main.c."""
import ctypes as C, os, sys, struct, numpy as np
from ctypes import wintypes as T
from PIL import Image
CORE = '../tools/dc/flycast/flycast_libretro.dll'; W, H = 640, 480; V, U = C.c_void_p, C.c_uint
class Info(C.Structure): _fields_ = [('path', C.c_char_p), ('data', V), ('size', C.c_size_t), ('meta', C.c_char_p)]
class Geo(C.Structure): _fields_ = [('bw', U), ('bh', U), ('mw', U), ('mh', U), ('aspect', C.c_float), ('fps', C.c_double), ('rate', C.c_double)]
class Hw(C.Structure): _fields_ = [('kind', C.c_int), ('reset', V), ('fbo', V), ('proc', V), ('depth', C.c_bool), ('stencil', C.c_bool), ('bottom', C.c_bool), ('major', U), ('minor', U), ('cache', C.c_bool), ('destroy', V), ('debug', C.c_bool)]
class Var(C.Structure): _fields_ = [('key', C.c_char_p), ('value', C.c_char_p)]
class Pfd(C.Structure): _fields_ = [('size', T.WORD), ('ver', T.WORD), ('flags', T.DWORD), ('kind', C.c_ubyte), ('bits', C.c_ubyte), ('a', C.c_ubyte*13), ('depth', C.c_ubyte), ('stencil', C.c_ubyte), ('b', C.c_ubyte*3), ('c', T.DWORD*3)]
class Gl:
    """A context of OpenGL 4.3 nobody sees."""
    def __init__(s):
        u, g, s.lib = C.WinDLL('user32'), C.WinDLL('gdi32'), C.WinDLL('opengl32'); u.CreateWindowExW.restype = V; u.CreateWindowExW.argtypes = [T.DWORD, T.LPCWSTR, T.LPCWSTR, T.DWORD]+[C.c_int]*4+[V]*4; u.GetDC.restype = V; u.GetDC.argtypes = [V]
        for n, a, r in (('wglCreateContext', [V], V), ('wglMakeCurrent', [V, V], C.c_bool), ('wglGetProcAddress', [C.c_char_p], V)): f = getattr(s.lib, n); f.argtypes, f.restype = a, r
        s.dc = u.GetDC(u.CreateWindowExW(0, 'STATIC', 'demo', 0, 0, 0, 64, 64, None, None, None, None)); p = Pfd(size=C.sizeof(Pfd), ver=1, flags=0x24, bits=32, depth=24, stencil=8); g.ChoosePixelFormat.argtypes = [V, V]; g.SetPixelFormat.argtypes = [V, C.c_int, V]
        assert g.SetPixelFormat(s.dc, g.ChoosePixelFormat(s.dc, C.byref(p)), C.byref(p)); old = s.lib.wglCreateContext(s.dc); assert s.lib.wglMakeCurrent(s.dc, old)
        a = (C.c_int*7)(0x2091, 4, 0x2092, 3, 0x9126, 1, 0); s.rc = C.WINFUNCTYPE(V, V, V, V)(s.lib.wglGetProcAddress(b'wglCreateContextAttribsARB'))(s.dc, None, a); assert s.rc and s.lib.wglMakeCurrent(s.dc, s.rc)
        k = C.WinDLL('kernel32'); k.GetProcAddress.argtypes = [V, C.c_char_p]; k.GetProcAddress.restype = V; s.old = lambda n: k.GetProcAddress(s.lib._handle, n)
        t = (U*2)(); fb = U(); s.call('glGenTextures', 2, t); s.call('glGenFramebuffers', 1, C.byref(fb)); s.fbo = fb.value; s.call('glBindFramebuffer', 0x8D40, s.fbo)
        for i, (inner, fmt, kind) in enumerate(((0x8058, 0x1908, 0x1401), (0x88F0, 0x84F9, 0x84FA))): s.call('glBindTexture', 0xDE1, t[i]); s.call('glTexImage2D', 0xDE1, 0, inner, W, H, 0, fmt, kind, None); s.call('glTexParameteri', 0xDE1, 0x2801, 0x2600); s.call('glFramebufferTexture2D', 0x8D40, (0x8CE0, 0x821A)[i], 0xDE1, t[i], 0)
        assert C.WINFUNCTYPE(U, U)(s.proc(b'glCheckFramebufferStatus'))(0x8D40) == 0x8CD5; s.buf = C.create_string_buffer(W*H*4)
    def proc(s, n): return s.lib.wglGetProcAddress(n) or s.old(n)
    def call(s, n, *a): C.WINFUNCTYPE(None, *[V if q is None or not isinstance(q, int) else C.c_int64 for q in a])(s.proc(n.encode()))(*[C.cast(q, V) if isinstance(q, (C.Array,)) else q for q in a])
    def read(s): s.call('glBindFramebuffer', 0x8CA8, s.fbo); s.call('glReadPixels', 0, 0, W, H, 0x1908, 0x1401, s.buf); return s.buf.raw
# the finer sorting, by pixel, loses a relief wherever something else shows through before it: not used
OPT = dict(hle_bios='enabled', internal_resolution='640x480', alpha_sorting='per-triangle (normal)', threaded_rendering='disabled', enable_dsp='disabled', cable_type='VGA', broadcast='NTSC', region='USA', auto_skip_frame='disabled', frame_skipping='disabled', volume_modifier_enable='enabled', delay_frame_swapping='disabled', emulate_framebuffer='disabled', pvr2_filtering='disabled', texupscale='1', anisotropic_filtering='1', gdrom_fast_loading='disabled', sh4clock='200', mipmapping='enabled', fog='enabled', dc_32mb_mod='disabled')
class Console:
    def __init__(s, rom='build/demo.gdi', options={}, core=CORE, loud=False):
        s.gl = Gl(); s.L = C.CDLL(os.path.abspath(core)); s.snd, s.log, s.asked, s.pic, s.hw, s.new = [], [], {}, None, None, 0; s.dir = C.c_char_p(os.path.abspath('build').encode()); s.opt = {k: C.c_char_p(v.encode()) for k, v in {**OPT, **options}.items()}
        LOG = C.CFUNCTYPE(None, C.c_int, C.c_char_p, *[C.c_uint64]*6)
        def say(lv, f, *a):
            f = C.string_at(a[0]).decode('latin1') if f.startswith(b'%s') else (f, a); s.log.append((lv, f))
            if loud and lv > 0: print(lv, f, flush=True)
        s.say = LOG(say); s.fbo = C.CFUNCTYPE(C.c_size_t)(lambda: s.gl.fbo); s.proc = C.CFUNCTYPE(V, C.c_char_p)(s.gl.proc)
        def env(cmd, d):
            cmd &= 0xffff
            if cmd in (9, 31): C.cast(d, C.POINTER(C.c_char_p))[0] = s.dir; return True
            if cmd == 3: C.cast(d, C.POINTER(C.c_bool))[0] = True; return True
            if cmd == 10: return True
            if cmd == 27: C.cast(d, C.POINTER(V))[0] = C.cast(s.say, V).value; return True
            if cmd == 56: C.cast(d, C.POINTER(U))[0] = 3; return True        # OpenGL, core
            if cmd == 14: s.hw = C.cast(d, C.POINTER(Hw))[0]; q = C.cast(d, C.POINTER(Hw)); q[0].fbo = C.cast(s.fbo, V).value; q[0].proc = C.cast(s.proc, V).value; return s.hw.kind in (1, 3)
            if cmd == 15:
                v = C.cast(d, C.POINTER(Var)); k = v[0].key.decode().split('_', 1)[1]; s.asked[k] = k in s.opt
                if k in s.opt: v[0].value = s.opt[k].value; return True
            return False
        def video(d, w, h, pitch): s.new = bool(d); s.size = (w, h)
        def audio(d, n): s.snd.append(C.string_at(d, n*4)); return n
        F = [C.CFUNCTYPE(C.c_bool, U, V)(env), C.CFUNCTYPE(None, V, U, U, C.c_size_t)(video), C.CFUNCTYPE(C.c_size_t, V, C.c_size_t)(audio), C.CFUNCTYPE(None, C.c_int16, C.c_int16)(lambda l, r: s.snd.append(struct.pack('<2h', l, r))), C.CFUNCTYPE(None)(lambda: None), C.CFUNCTYPE(C.c_int16, U, U, U, U)(lambda *a: 0)]; s.keep = F
        for n, f in zip(('environment', 'video_refresh', 'audio_sample_batch', 'audio_sample', 'input_poll', 'input_state'), F): getattr(s.L, 'retro_set_'+n)(f)
        s.L.retro_init(); i = Info(os.path.abspath(rom).encode(), None, 0, None); s.L.retro_load_game.restype = C.c_bool; assert s.L.retro_load_game(C.byref(i)), 'not loaded'; C.CFUNCTYPE(None)(s.hw.reset)()
        s.L.retro_get_memory_data.restype = V; g = Geo(); s.L.retro_get_system_av_info(C.byref(g)); s.rate, s.fps = g.rate, g.fps; s.mem = None
    def run(s, look=True):
        s.L.retro_run()
        if s.new and look: s.pic = s.gl.read()
        s.mem = s.mem or s.L.retro_get_memory_data(2)
    def image(s): return Image.frombytes('RGBA', (W, H), s.pic).convert('RGB').transpose(Image.FLIP_TOP_BOTTOM) if s.pic else Image.new('RGB', (W, H))
    def ram(s, at, n): return C.string_at(s.mem+(at & 0xffffff), n)
    def poke(s, at, b): C.memmove(s.mem+(at & 0xffffff), b, len(b))
def leave():
    """The core falls over when it is closed: the process ends without closing it."""
    sys.stdout.flush(); k = C.WinDLL('kernel32'); k.GetCurrentProcess.restype = V; k.TerminateProcess.argtypes = [V, U]; k.TerminateProcess(k.GetCurrentProcess(), 0)
