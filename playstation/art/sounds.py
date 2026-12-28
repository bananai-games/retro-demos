"""Makes assets/sounds/: the instruments, each a short wave of our own. A loop is a whole
number of turns, so that it meets itself. The names carry the loop's length and the note."""
import numpy as np, wave, os, glob
R = 44100; rng = np.random.default_rng(7)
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
    n = 28*584      # a multiple of the chip's blocks
    save('strings', bank(n, 97, lambda h, f: h**-1.02/(1+(f/6800)**4), (0, 0, -.45, .45, -.8, .8), 1), n, midi(97*R/n))
    save('choir', bank(n, 137, lambda h, f: h**-.3*(formant(f, ((640, 210, 1), (1080, 260, .62), (2600, 420, .24), (3300, 500, .14), (4200, 600, .06)))+.02/(1+f/900)), (0, 0, -.42, .42, -.7, .7), 2), n, midi(137*R/n))
    m = 28*146; save('lead', bank(m, 71, lambda h, f: (h**-.85 if h % 2 else .6*h**-1.05)/(1+(f/8500)**4), (0, .3, -.3), 3), m, midi(71*R/m))
    save('flute', bank(m, 71, lambda h, f: (1, .34, .2, .07, .04, .02)[h-1] if h < 7 else 0, (0,), 4), m, midi(71*R/m))
    save('brass', bank(m, 71, lambda h, f: h**-.6*(1/(1+(f/2600)**3)), (0, .28, -.28), 5), m, midi(71*R/m))
def plucked():
    def string(hz, secs, soft, loop, dull=.9):      # a string let go: the end of it is made to turn
        P = R/hz; n = int(secs*R); x = np.zeros(n)
        t = np.arange(n)/R; r = np.random.default_rng(int(hz)); k = 1
        while k*hz < 12000: x += np.sin(2*np.pi*k*hz*t)*np.sin(np.pi*k*.23)/k**soft*np.exp(-t*(1.2+k*dull)*3); k += 1
        return x
    p = 84; hz = R/p
    x = string(hz, .7, .9, p, .5); n = len(x)//p*p; x = x[:n]; save('harp', close(x, p*4), p*4, midi(hz)); x = string(hz/2, 1.1, 1.05, p, .22); n = len(x)//(2*p)*2*p; x = x[:n]; save('guitar', close(x, p*8), p*8, midi(hz/2))
    p = 336; hz = R/p; n = p*40; t = np.arange(n)/R; k = np.arange(1, 60); snap = rng.normal(0, 1, n)*np.exp(-t*260)*.5
    x = sum(np.sin(2*np.pi*q*hz*t+.3*q)*q**-.75*np.exp(-t*(3+q*1.9)) for q in k if q*hz < 11000)+snap; save('slap', close(x, p*2), p*2, midi(hz))
    x = sum(np.sin(2*np.pi*q*hz*t)*q**-1.*(1/(1+(q*hz/(260+1500*np.exp(-t*16)))**4)**.5) for q in k if q*hz < 9000); save('bass', close(x, p*2), p*2, midi(hz))
    p = 64; p = 84; n = p*220; t = np.arange(n)/R; hz = R/p; x = sum(a*np.sin(2*np.pi*q*hz*t)*np.exp(-t*d) for q, a, d in ((1, 1, 2), (4, .5, 9), (10, .28, 26), (17, .14, 50))); save('bell', close(x, p*8), p*8, midi(hz))
def close(x, l):      # the last turn becomes like the one before it, so that the loop has no step
    x = x.copy(); f = np.linspace(0, 1, l); x[-l:] = x[-l:]*(1-f)+x[-2*l:-l]*f; return x
def drums():
    def hit(name, x, rate): x = x[:len(x)//28*28]; save(name, x, 0, midi(440), rate)
    r = 44100; T = lambda s: np.arange(int(s*r))/r; hiss = lambda t: rng.normal(0, 1, len(t))
    t = T(.34); f = 46+210*np.exp(-t*36); hit('kick', np.tanh(1.8*(np.sin(2*np.pi*np.cumsum(f)/r)*np.exp(-t*9)+hiss(t)*.5*np.exp(-t*420))), r)
    t = T(.36); z = hiss(t); z = z-np.convolve(z, np.ones(9)/9, 'same')*.85; hit('snare', np.tanh(1.8*(z*.6*np.exp(-t*13)+z*.35*np.exp(-((t-.016)/.006)**2)+np.sin(2*np.pi*(188*t+.9*(1-np.exp(-t*60))))*.8*np.exp(-t*22))), r)
    t = T(.10); hit('hat', np.diff(np.diff(hiss(t), prepend=0), prepend=0)*np.exp(-t*52), r); t = T(.34); hit('open', np.diff(np.diff(hiss(t), prepend=0), prepend=0)*np.exp(-t*11), r)
    t = T(1.7); z = np.diff(hiss(t), prepend=0); m = sum(np.sin(2*np.pi*q*t+q) for q in (3120, 4270, 5210, 6830, 7990)); hit('crash', z*np.exp(-t*3)+.12*m*np.exp(-t*4), r)
    t = T(.6); f = 78+70*np.exp(-t*16); hit('drum', np.sin(2*np.pi*np.cumsum(f)/r)*np.exp(-t*6)+.3*np.sin(2*np.pi*np.cumsum(f*1.52)/r)*np.exp(-t*12)+hiss(t)*.22*np.exp(-t*90), r)
    t = T(.22); hit('clap', (z := np.diff(hiss(t), prepend=0)+.3*hiss(t))*sum(np.exp(-np.abs(t-q)*k)*(t >= q-.002) for q, k in ((.002, 260), (.013, 260), (.026, 34))), r)
    t = T(1.6); f = 200*(1+7*(t/1.6)**2); hit('sweep', hiss(t)*(t/1.6)**2*.5+np.sin(2*np.pi*np.cumsum(f)/r)*(t/1.6)**2*.25, r)
if __name__ == '__main__': loops(); plucked(); drums(); open('assets/sounds/list.txt', 'w').write('\n'.join(L)+'\n'); print('\n'.join(L))
