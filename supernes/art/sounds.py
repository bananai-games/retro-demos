"""Makes assets/sounds/: the instruments, each a short wave of our own. A loop is a whole
number of turns, so that it meets itself. The names carry the loop's length and the note."""
import numpy as np, wave, os, glob
R = 32000; rng = np.random.default_rng(7)
def save(name, x, loop, note, rate=R, gain=.92):
    x = x/np.abs(x).max()*gain; w = wave.open(f'assets/sounds/{name}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x*32767).astype('<i2').tobytes()); w.close(); L.append(f'{name} {len(x)} {loop} {note:.4f}')
L = []; midi = lambda hz: 69+12*np.log2(hz/440)
def bank(n, turns, amp, voices, seed):      # many players of one note, a hair apart, in n samples
    r = np.random.default_rng(seed); t = np.arange(n); x = np.zeros(n)
    for v in voices:
        for h in range(1, 60):
            k = h*turns+round(v*h) if v else h*turns
            if k > n*.46: break
            x += amp(h, k*R/n)*np.sin(2*np.pi*(k*t/n+r.random()))
    return x
formant = lambda f, F: sum(a*np.exp(-((f-c)/b)**2) for c, b, a in F)
def loops():
    n = 4096
    save('strings', bank(n, 34, lambda h, f: h**-1.05/(1+(f/5200)**4), (0, 0, -.38, .38), 1), n, midi(34*R/n))
    save('choir', bank(n, 48, lambda h, f: h**-.35*(formant(f, ((640, 210, 1), (1080, 260, .62), (2600, 420, .22), (3300, 500, .12)))+.03/(1+f/900)), (0, 0, -.36, .36), 2), n, midi(48*R/n))
    save('lead', bank(2048, 48, lambda h, f: (h**-.9 if h % 2 else .55*h**-1.1)/(1+(f/6500)**4), (0, .25), 3), 2048, midi(48*R/2048))
    save('flute', bank(1024, 16, lambda h, f: (1, .34, .2, .07, .04, .02)[h-1] if h < 7 else 0, (0,), 4), 1024, midi(16*R/1024))
    save('brass', bank(2048, 48, lambda h, f: h**-.62*(1/(1+(f/2300)**3)), (0, .22), 5), 2048, midi(48*R/2048))
def plucked():
    def string(hz, secs, soft, loop):      # a string let go: the end of it is made to turn
        P = R/hz; n = int(secs*R); x = np.zeros(n)
        t = np.arange(n)/R; r = np.random.default_rng(int(hz)); k = 1
        while k*hz < 12000: x += np.sin(2*np.pi*k*hz*t)*np.sin(np.pi*k*.23)/k**soft*np.exp(-t*(1.2+k*.9)*3); k += 1
        return x
    p = 64; hz = R/p
    x = string(hz, .24, .9, p); n = len(x)//p*p; x = x[:n]; save('harp', close(x, p*4), p*4, midi(hz))
    p = 256; hz = R/p; n = p*14; t = np.arange(n)/R; k = np.arange(1, 60); snap = rng.normal(0, 1, n)*np.exp(-t*260)*.5
    x = sum(np.sin(2*np.pi*q*hz*t+.3*q)*q**-.75*np.exp(-t*(3+q*1.9)) for q in k if q*hz < 11000)+snap; save('slap', close(x, p*2), p*2, midi(hz))
    x = sum(np.sin(2*np.pi*q*hz*t)*q**-1.*(1/(1+(q*hz/(260+1500*np.exp(-t*16)))**4)**.5) for q in k if q*hz < 9000); save('bass', close(x, p*2), p*2, midi(hz))
    p = 64; n = p*48; t = np.arange(n)/R; hz = R/p; x = sum(a*np.sin(2*np.pi*q*hz*t)*np.exp(-t*d) for q, a, d in ((1, 1, 2), (4, .5, 9), (10, .28, 26), (17, .14, 50))); save('bell', close(x, p*8), p*8, midi(hz))
def close(x, l):      # the last turn becomes like the one before it, so that the loop has no step
    x = x.copy(); f = np.linspace(0, 1, l); x[-l:] = x[-l:]*(1-f)+x[-2*l:-l]*f; return x
def drums():
    t = np.arange(int(.26*16000))/16000; f = 47+190*np.exp(-t*38); x = np.sin(2*np.pi*np.cumsum(f)/16000)*np.exp(-t*11)+rng.normal(0, .5, len(t))*np.exp(-t*500); save('kick', np.tanh(x*1.7), 0, midi(440), 16000)
    t = np.arange(int(.24*R*.75))/(R*.75); z = rng.normal(0, 1, len(t)); z = z-np.convolve(z, np.ones(6)/6, 'same')*.8; x = np.tanh(1.8*(z*.55*np.exp(-t*17)+np.sin(2*np.pi*(186*t+.9*(1-np.exp(-t*60))))*.9*np.exp(-t*24))); save('snare', x, 0, midi(440), 24000)
    t = np.arange(int(.09*R))/R; z = rng.normal(0, 1, len(t)); z = np.diff(np.diff(z, prepend=0), prepend=0); save('hat', z*np.exp(-t*55), 0, midi(440))
    n = 16000; t = np.arange(n)/20000; z = rng.normal(0, 1, n); z = np.diff(z, prepend=0)+.4*z; save('crash', z*(np.exp(-t*5.5)+.4*np.exp(-t*40)), 0, midi(440), 20000)
    t = np.arange(int(.36*12000))/12000; f = 74+60*np.exp(-t*18); x = np.sin(2*np.pi*np.cumsum(f)/12000)*np.exp(-t*8)+.3*np.sin(2*np.pi*np.cumsum(f*1.52)/12000)*np.exp(-t*14)+rng.normal(0, .25, len(t))*np.exp(-t*90); save('drum', x, 0, midi(440), 12000)
if __name__ == '__main__': loops(); plucked(); drums(); open('assets/sounds/list.txt', 'w').write('\n'.join(L)+'\n'); print('\n'.join(L))
