"""python film.py: build/demo.mp4, the demo from its first picture, left to run by itself; the emulator writes down its pictures and
its sound, and Blender makes the film."""
import glob, shutil; from shoot import *
U = ctypes.windll.user32
def leave(pid):
    """Our own emulator's windows are asked to close, so that it ends its files well."""
    @ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def each(h, _):
        q = W.DWORD(); U.GetWindowThreadProcessId(h, ctypes.byref(q)); q.value == pid and U.IsWindowVisible(h) and U.PostMessageW(h, 0x10, 0, 0); return True
    U.EnumWindows(each, 0)
if __name__ == '__main__':
    for f in glob.glob(USER+'/Dump/Frames/*')+glob.glob(USER+'/Dump/Audio/*'): os.remove(f)
    d = Demo(film=True); d.poke('ask', 601); time.sleep(2.5); N = d.talk()['pictures']; was = d.talk()['late']; d.poke('ask', 0); end = time.time()+N/60*2
    while d.talk()['now'] <= N and time.time() < end: time.sleep(.1)
    print('late', d.talk()['late']-was, 'of', N); time.sleep(1); leave(d.p.pid)
    try: d.p.wait(15)
    except subprocess.TimeoutExpired: print('it did not leave by itself'); d.close()
    F = glob.glob(USER+'/Dump/Frames/*')+glob.glob(USER+'/Dump/Audio/*'); print([(os.path.basename(f), os.path.getsize(f) >> 10) for f in F])
    for f in F:
        if f.endswith('.avi'): shutil.copy(f, 'build/film.avi')
        if 'dsp' in os.path.basename(f): shutil.copy(f, 'build/film.wav')
