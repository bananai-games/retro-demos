"""python film.py: build/demo.mp4, the demo from its first picture, left to run by itself; the emulator records it, with its
sound, and Blender makes the film."""
import glob, ctypes, ctypes.wintypes as W, subprocess; from shoot import *
U = ctypes.windll.user32; HERE_ = os.path.abspath('.').replace('\\', '/')
def key(pid, vk=0x78):
    """F9 to the windows of our own emulator: begins to record, or stops."""
    @ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def each(h, _):
        q = W.DWORD(); U.GetWindowThreadProcessId(h, ctypes.byref(q))
        if q.value == pid: win.append(h); U.EnumChildWindows(h, each, 0)
        return True
    win = []; U.EnumWindows(each, 0); win[:] = [h for h in dict.fromkeys(win) if U.IsWindowVisible(h)]; scan = U.MapVirtualKeyW(vk, 0) << 16 | 1
    for h in win: U.PostMessageW(h, 0x100, vk, scan)
    time.sleep(.08); [U.PostMessageW(h, 0x101, vk, scan | 3 << 30) for h in win]; return len(win)
def record():
    V = EMU.replace('pcsx2-qt.exe', 'videos/'); old = set(glob.glob(V+'*')); d = Demo(); d.poke(d.at, 1); time.sleep(.5); print('windows', key(d.p.pid)); time.sleep(1); new = set(glob.glob(V+'*'))-old
    if not new: print(d.text()[-1500:]); raise SystemExit('nothing is being recorded')
    d.poke(d.at, 0); N = d.talk()['pictures']; t = time.time()
    while time.time()-t < 100:
        time.sleep(.2); q = d.talk()
        if q['now'] >= N: break
    print(q, 'in', round(time.time()-t, 1), 's'); time.sleep(1.5); key(d.p.pid); time.sleep(1.5); d.close(); f = new.pop(); print(f, os.path.getsize(f)//1024, 'KB'); return f, N
if __name__ == '__main__': f, N = record(); os.replace(f, 'build/film.mkv')
