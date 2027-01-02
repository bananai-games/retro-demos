"""A game played by core/play.c (-DPLAYERS=2: a byte a tick), as build/film.h: how many ticks, what is held."""
import sys, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); m = open(sys.argv[1], 'rb').read(); o = []; i = 0
while i < len(m):
    n = 1
    while i+n < len(m) and m[i+n] == m[i] and n < 255: n += 1
    o += [n, m[i]]; i += n
open('build/film.h', 'w', newline='\n').write(f'#define FILM_SEED {sys.argv[2]}\n#define FILM_TICKS {len(m)}\nstatic const u8 MOVES[] = {{ {", ".join(map(str, o+[0, 0]))} }};\n'); print('film:', len(m), 'ticks,', len(o), 'bytes')
