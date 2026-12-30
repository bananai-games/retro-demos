"""The PS2 emulator PCSX2 as a program of its own, spoken to from outside: starts a demo, and reads and writes the console's
memory through its small door for tools (PINE, on this computer only)."""
import socket, struct, subprocess, time, os, atexit
HERE = os.path.dirname(os.path.abspath(__file__)); EMU = HERE+'/../tools/ps2/pcsx2/pcsx2-qt.exe'; PORT = 28011
class Ps2:
    def __init__(s, elf='build/demo.elf', log='build/pcsx2.log', extra=()):
        if os.path.exists(log): os.remove(log)
        s.log = log; s.p = subprocess.Popen([EMU, '-batch', '-nogui', '-fastboot', *extra, '-elf', os.path.abspath(elf), os.path.abspath('build/demo.iso'), '-logfile', os.path.abspath(log)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); atexit.register(s.close); s.k = None
        for _ in range(100):
            time.sleep(.2)
            try: s.k = socket.create_connection(('127.0.0.1', PORT), 2); break
            except OSError:
                if s.p.poll() is not None: raise SystemExit('the emulator has gone')
        if not s.k: raise SystemExit('the emulator does not answer')
        s.k.settimeout(20)
    def say(s, b, n):
        s.k.sendall(struct.pack('<I', len(b)+4)+b); o = b''
        while len(o) < 4 or len(o) < struct.unpack('<I', o[:4])[0]:
            q = s.k.recv(65536)
            if not q: raise SystemExit('the emulator has closed')
            o += q
        return o[5:] if o[4] == 0 else None
    def words(s, at, n): o = s.say(b''.join(struct.pack('<BI', 2, at+4*i) for i in range(n)), n); return struct.unpack(f'<{n}I', o[:4*n]) if o else (0,)*n
    def poke(s, at, v): s.say(struct.pack('<BII', 6, at, v), 0)
    def text(s): return open(s.log, errors='replace').read() if os.path.exists(s.log) else ''
    def close(s):
        if s.p.poll() is None: s.p.terminate(); s.p.wait(10)
