import numpy as np
def noise(n, f, seed): r = np.random.default_rng(seed).random((f, f)); p = np.arange(n)*f/n; i = p.astype(int); u = p-i; u = u*u*(3-2*u); a = lambda y, x: r[((i+y) % f)[:, None], ((i+x) % f)[None]]; U, V = u[:, None], u[None]; return (a(0, 0)*(1-V)+a(0, 1)*V)*(1-U)+(a(1, 0)*(1-V)+a(1, 1)*V)*U
