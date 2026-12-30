"""The GameCube emulator Dolphin as a program of its own: starts a demo and reads and writes the console's memory from outside,
where it finds four words that the demo keeps there (`talk` in src/main.c)."""
import ctypes, ctypes.wintypes as W, struct, subprocess, time, os, atexit
HERE = os.path.dirname(os.path.abspath(__file__)); EMU = HERE+'/../tools/gc/dolphin/Dolphin-x64/Dolphin.exe'; USER = HERE+'/../tools/gc/user'; K = ctypes.WinDLL('kernel32', use_last_error=True)
MAIN = '[Analytics]\nEnabled = False\nPermissionAsked = True\n[AutoUpdate]\nUpdateTrack =\n[Interface]\nConfirmStop = False\nUsePanicHandlers = False\nOnScreenDisplayMessages = False\nShowActiveTitle = False\n[Core]\nCPUThread = True\nGFXBackend = {gfx}\nDSPHLE = True\nSkipIPL = True\nProgressive = True\nFastmem = True\nEmulationSpeed = {speed}\n[Display]\nRenderToMain = False\nRenderWindowWidth = 640\nRenderWindowHeight = 480\n[DSP]\nDumpAudio = {film}\nDumpAudioSilent = True\nBackend = {sound}\nVolume = {volume}\n[Movie]\nDumpFrames = {film}\nDumpFramesSilent = True\n[Input]\nBackgroundInput = False\n'
GFX = '[Settings]\nInternalResolution = 1\nEFBScale = 1\nMSAA = 1\nDumpFramesAsImages = False\nUseFFV1 = True\nShaderCompilationMode = 0\nWaitForShadersBeforeStarting = True\nSafeTextureCacheColorSamples = 0\nFastDepthCalc = False\nInternalResolutionFrameDumps = True\nFrameDumpsResolutionType = 2\nAspectRatio = 3\n[Hacks]\nEFBToTextureEnable = {virtual}\nXFBToTextureEnable = {virtual}\nDeferEFBCopies = False\nEFBScaledCopy = False\nImmediateXFBEnable = False\nBBoxEnable = False\n[Hardware]\nVSync = False\n'
class Info(ctypes.Structure): _fields_ = [('base', ctypes.c_uint64), ('first', ctypes.c_uint64), ('how0', W.DWORD), ('part', W.WORD), ('size', ctypes.c_uint64), ('state', W.DWORD), ('how', W.DWORD), ('type', W.DWORD)]
K.VirtualQueryEx.argtypes = [W.HANDLE, ctypes.c_uint64, ctypes.POINTER(Info), ctypes.c_size_t]; K.VirtualQueryEx.restype = ctypes.c_size_t; K.ReadProcessMemory.argtypes = [W.HANDLE, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]; K.WriteProcessMemory.argtypes = K.ReadProcessMemory.argtypes; K.OpenProcess.restype = W.HANDLE
class GameCube:
    NAMES = 'ask now pictures late busy corners song fb gpu heavy waits room free'.split()
    def __init__(s, disc='build/demo.iso', film=False, speed=1.0, gfx='D3D11'):
        os.makedirs(USER+'/Config', exist_ok=True); open(USER+'/Config/Dolphin.ini', 'w').write(MAIN.format(gfx=gfx, speed=speed, film=film, sound='Cubeb' if film else 'No Audio Output', volume=100)); open(USER+'/Config/GFX.ini', 'w').write(GFX.format(virtual=film))
        s.p = subprocess.Popen([EMU, '-u', os.path.abspath(USER), '-b', '-e', os.path.abspath(disc)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); atexit.register(s.close); s.h = K.OpenProcess(0x438, False, s.p.pid); s.base = 0; end = time.time()+40
        while time.time() < end and s.p.poll() is None:
            time.sleep(.3)
            if s.find(): break
        if not s.base: raise SystemExit('the demo did not start')
        while not s.talk()['now']:
            time.sleep(.1)
            if time.time() > end: raise SystemExit(f'the demo has stopped: {s.talk()}')
    def find(s):
        """The console's memory: a piece of 24 MB or more, with the four words in it."""
        at, q = 0, Info(); sign = struct.pack('>4I', 0x41584f47, 0x43544c4b, 0x5a17c0de, 0x9abcdef1)
        while K.VirtualQueryEx(s.h, at, ctypes.byref(q), ctypes.sizeof(q)):
            if q.state == 0x1000 and q.type == 0x40000 and 24 << 20 <= q.size <= 64 << 20:
                b = s.raw(q.base, 24 << 20); i = b.find(sign) if b else -1
                while i >= 0 and i & 31: i = b.find(sign, i+1)
                if i >= 0 and struct.unpack_from('>I', b, i+24)[0]: s.base, s.at = q.base, i; return True
            at = q.base+q.size
    def raw(s, at, n): b = ctypes.create_string_buffer(n); return b.raw if K.ReadProcessMemory(s.h, at, b, n, None) else None
    def read(s, at, n): return s.raw(s.base+(at & 0x1ffffff), n)
    def poke(s, name, v): b = struct.pack('>I', v); K.WriteProcessMemory(s.h, s.base+s.at+16+4*s.NAMES.index(name), b, 4, None)
    def talk(s): return dict(zip(s.NAMES, struct.unpack('>13I', s.read(s.at+16, 52) or bytes(52))))
    def close(s):
        if s.p.poll() is None: s.p.terminate(); s.p.wait(10)
