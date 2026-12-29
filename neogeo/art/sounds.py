"""assets/sounds/: drums, a distorted guitar in two takes, a choir with strings. All of it is
computed here; nothing was recorded from anywhere."""
import numpy as np, wave
rng = np.random.default_rng(7); RA, RB = 18518, 22050; CH = dict(Em=(40, 3), C=(36, 4), Am=(45, 3), B=(47, 4), D=(38, 4), E=(40, 4), G=(43, 4), Bm=(47, 3), F=(41, 4))
def save(n, x, r, gain=.95): x = x/np.abs(x).max()*gain; w = wave.open(f'assets/sounds/{n}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def low(x, f, r, k=4): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/r); return np.fft.irfft(X/(1+(q/f)**k), len(x))
def high(x, f, r): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/r); return np.fft.irfft(X*(q/f)**4/(1+(q/f)**4), len(x))
hz = lambda m: 440*2**((m-69)/12)
def guitar(m, secs, take, muted):      # strings let go together into a stage that bends them; made four times as fine
    R = RA*4; t = np.arange(int(secs*R))/R; g = np.random.default_rng(take*100+m); x = np.zeros(len(t))
    for s, a in ((0, 1), (7, .9), (12, .7)):
        f = hz(m+s)*2**(g.normal(0, 4)/1200); late = g.uniform(0, .006)
        for k in range(1, 34):
            if k*f > 7000: break
            x += a*np.sin(2*np.pi*k*f*(1+.00004*k*k)*(t-late)+g.uniform(0, 6))*np.sin(np.pi*k*(.13+.02*take))/k**.9*np.exp(-t*((9+k*2.2) if muted else (.5+k*.12)))
    x = np.tanh(x*(7 if not muted else 6)+.15)-.15; x = high(low(x, 4300, R, 6), 85, R); x += .5*low(high(x, 900, R), 2600, R); return x[::4]*np.minimum(1, (len(t)//4-np.arange(len(x[::4])))/300)
def choir(root, third, secs=2.0):
    t = np.arange(int(secs*RB))/RB; x = np.zeros(len(t)); F = ((600, 200, 1), (1050, 240, .7), (2600, 420, .3), (3400, 600, .15))
    for m in (root+24, root+24+third, root+31, root+36):
        for v in range(5):
            f = hz(m)*2**(rng.normal(0, 7)/1200); ph = 2*np.pi*f*t+.9*np.sin(2*np.pi*(4.6+rng.random())*t+rng.random()*6)*.25
            for k in range(1, 22):
                if k*f > 9000: break
                x += (.55*sum(a*np.exp(-((k*f-c)/b)**2) for c, b, a in F)+.35/k/(1+(k*f/4200)**2))*np.sin(k*ph+rng.random()*6)
    return x*np.minimum(1, t/.05)*np.minimum(1, (secs-t)/.12)
r = RA; T = lambda s: np.arange(int(s*r))/r; hiss = lambda t: rng.normal(0, 1, len(t))
t = T(.36); f = 48+230*np.exp(-t*38); save('kick', np.tanh(2.2*(np.sin(2*np.pi*np.cumsum(f)/r)*np.exp(-t*8.5)+hiss(t)*.5*np.exp(-t*400))), r)
t = T(.42); z = hiss(t); save('snare', np.tanh(2*(high(z, 1400, r)*.6*np.exp(-t*11)+z*.3*np.exp(-t*60)+np.sin(2*np.pi*(192*t+.9*(1-np.exp(-t*60))))*.9*np.exp(-t*20))), r)
for n, s, d in (('hat', .09, 55), ('open', .34, 10)): t = T(s); save(n, high(hiss(t), 6000, r)*np.exp(-t*d), r)
t = T(1.8); save('crash', high(hiss(t), 3000, r)*np.exp(-t*2.6)+.15*sum(np.sin(2*np.pi*q*t+q) for q in (3120, 4270, 5210, 6830, 7990))*np.exp(-t*4), r)
t = T(.6)
for n, b in (('tom', 82), ('tomlow', 58)): f = b+b*np.exp(-t*16); save(n, np.tanh(1.5*(np.sin(2*np.pi*np.cumsum(f)/r)*np.exp(-t*6)+hiss(t)*.25*np.exp(-t*80))), r)
t = T(1.8); f = 160*(1+8*(t/1.8)**2); save('sweep', high(hiss(t), 500, r)*(t/1.8)**2*.6+np.sin(2*np.pi*np.cumsum(f)/r)*(t/1.8)**2*.2, r)
t = T(1.6); f = 70*np.exp(-t*1.1)+24; save('roar', np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/r+2.5*np.sin(2*np.pi*31*t))+low(hiss(t), 900, r)*1.6)*np.minimum(1, t/.05)*np.exp(-t*1.9), r)
for n, (m, th) in CH.items():
    if n != 'E':
        for k in (0, 1): save(f'long{k}-{n}', guitar(m if m < 46 else m-12, 1.95, k, False), r); save(f'chug{k}-{n}', guitar(m if m < 46 else m-12, .14, k, True), r)
    save('choir-'+n, choir(m-(12 if m > 44 else 0), th), RB)
