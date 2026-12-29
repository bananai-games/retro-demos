"""000-lo: which of 256 lines a figure keeps when it shrinks. Level n keeps n+1 of them, the
order in which they come back being the console's (a line of every half, quarter, eighth...)."""
import numpy as np
def table():
    order = [128+i+j+k for i in (8, 12, 10, 14, 9, 13, 11, 15) for j in (0, 16, -8, 8) for k in (0, -128, 64, -64, 32, -96, 96, -32)]
    t = np.full((256, 256), 255, int); order = [v & 255 for v in order]
    for n in range(256): keep = sorted(order[:n+1]); t[n, :len(keep)] = keep
    return t
if __name__ == '__main__': t = table(); print(t[127][:20], sorted(t[255].tolist()) == list(range(256)))
