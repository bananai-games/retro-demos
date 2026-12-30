"""The Xbox emulator xemu as a program of its own: starts the demo from its own flash ROM and reads and writes the console's memory
from outside, where it finds four words that the demo keeps there (`talk` in src/main.c)."""
import ctypes, ctypes.wintypes as W, struct, subprocess, time, os, atexit
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/'); EMU = HERE+'/../tools/xbox/xemu'; K = ctypes.WinDLL('kernel32', use_last_error=True); SHOT, SOUND = 0x03c00000, 0x03e00000
TOML = "[general]\nshow_welcome = false\n[general.updates]\ncheck = false\n[display]\nrenderer = '{gfx}'\nsetup_nvidia_profile = false\n[display.window]\nstartup_size = '640x480'\nvsync = false\n[display.quality]\nsurface_scale = 1\n[audio]\nvolume_limit = {volume}\n[sys]\nmem_limit = '64'\n[sys.files]\nbootrom_path = ''\nflashrom_path = '{here}/build/flash.bin'\neeprom_path = '{emu}/eeprom.bin'\nhdd_path = ''\ndvd_path = '{here}/build/demo.iso'\n"
class Info(ctypes.Structure): _fields_ = [('base', ctypes.c_uint64), ('first', ctypes.c_uint64), ('how0', W.DWORD), ('part', W.WORD), ('size', ctypes.c_uint64), ('state', W.DWORD), ('how', W.DWORD), ('type', W.DWORD)]
K.VirtualQueryEx.argtypes = [W.HANDLE, ctypes.c_uint64, ctypes.POINTER(Info), ctypes.c_size_t]; K.VirtualQueryEx.restype = ctypes.c_size_t; K.ReadProcessMemory.argtypes = [W.HANDLE, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]; K.WriteProcessMemory.argtypes = K.ReadProcessMemory.argtypes; K.OpenProcess.restype = W.HANDLE
class Xbox:
    NAMES = 'ask now pictures late busy corners song shot step heavy state chip'.split()
    def __init__(s, gfx='VULKAN', volume=0, step=0, wait=12):
        emu = os.path.abspath(EMU).replace(os.sep, '/'); open(EMU+'/xemu.toml', 'w').write(TOML.format(gfx=gfx, volume=volume, here=HERE, emu=emu)); s.log = open(HERE+'/build/xemu.log', 'w')
        s.p = subprocess.Popen([EMU+'/xemu.exe'], stdout=s.log, stderr=s.log, cwd=EMU); atexit.register(s.close); s.h = K.OpenProcess(0x438, False, s.p.pid); s.base = 0; end = time.time()+wait
        while time.time() < end and s.p.poll() is None and not s.find(): time.sleep(.2)
        if not s.base: raise SystemExit(f'the demo did not start; {s.p.poll()}')
        if step: s.poke('step', 1); s.poke('ask', 1)
        while not s.talk()['now']:
            time.sleep(.05)
            if time.time() > end or s.p.poll() is not None: raise SystemExit(f'the demo has stopped: {s.talk()} {s.p.poll()}')
    def find(s):
        """The console's memory: a piece of 64 MB, with the four words in it."""
        at, q = 0, Info(); sign = struct.pack('<4I', 0x41584f47, 0x43544c4b, 0x5a17c0de, 0x9abcdef3)
        while K.VirtualQueryEx(s.h, at, ctypes.byref(q), ctypes.sizeof(q)):
            if q.state == 0x1000 and 64 << 20 <= q.size <= 1 << 30:
                b = s.raw(q.base, 4 << 20); i = b.find(sign, 0x200000) if b else -1
                if i >= 0 and struct.unpack_from('<I', b, i+56)[0]: s.base, s.at = q.base, i; return True
            at = q.base+q.size
    def raw(s, at, n): b = ctypes.create_string_buffer(n); return b.raw if K.ReadProcessMemory(s.h, at, b, n, None) else None
    def read(s, at, n): return s.raw(s.base+(at & 0x3ffffff), n)
    def poke(s, name, v): b = struct.pack('<I', v); K.WriteProcessMemory(s.h, s.base+s.at+16+4*s.NAMES.index(name), b, 4, None)
    def talk(s): return dict(zip(s.NAMES, struct.unpack('<12I', s.read(s.at+16, 48) or bytes(48))))
    def picture(s, n):
        """Asked for; the demo leaves it, and its piece of the song, where they can be read."""
        s.poke('ask', n); end = time.time()+20
        while s.talk()['now'] != n:
            time.sleep(.0005)
            if time.time() > end or s.p.poll() is not None: raise SystemExit(f'picture {n} did not come: {s.talk()} {s.p.poll()}')
        s.cost = s.talk(); return s.read(SHOT, 640*480*4), s.read(SOUND, s.cost['shot']*4)
    def close(s):
        if s.p.poll() is None: s.p.terminate(); s.p.wait(10)
