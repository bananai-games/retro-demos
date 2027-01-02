"""The hundred caves of Axo Neon (../../../axo-neon/assets/caves/ours) made to fit:
python convert.py writes hundred.txt, which is kept; only needed again if they change.
26 rows become 23, six live there at most, and of four kinds; the others are
changed for the nearest. The giant's four caves keep only the lower ledges."""
import json, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); FROM = HERE+'/../../../axo-neon/assets/caves/ours/'
KIND = dict(urchin='u', crab='c', hermit='c', star='u', puffer='p', octopus='p', jelly='j', cuttle='j')
LOOK = dict(smooth=0, bricks=1, wood=2, sand=3, ice=4, coral=0)
def squeeze(rows):
    """Takes away three rows, the emptiest and out of the widest gaps first. Which ones are left."""
    keep = list(range(26))
    for _ in range(3):
        best = None
        for k in range(2, len(keep)-1):
            r, up = rows[keep[k]], rows[keep[k-1]]
            lone = sum(a != b for a, b in zip(r, up)); gap = 0
            if '#' not in r[2:-2]:
                a = b = k
                while '#' not in rows[keep[a-1]][2:-2] and a > 1: a -= 1
                while '#' not in rows[keep[b+1]][2:-2] and b < len(keep)-2: b += 1
                gap = b-a+1
            cost = (lone*3-gap*2-(4 if gap > 4 else 0)+(8 if gap in (1, 2) else 0), k)
            if best is None or cost < best: best = cost
        keep.pop(best[1])
    return keep
def cave(n):
    m = json.load(open(f'{FROM}{n:03d}.tmj')); p = {x['name']: x['value'] for x in m['properties']}; d = m['layers'][0]['data']; boss = n % 25 == 0
    rows = [''.join('#' if d[r*32+c] else '.' for c in range(32)) for r in range(26)]; keep = squeeze(rows); out = ['#'*32]+[rows[k] for k in keep]; assert len(out) == 24
    out = [list('##'+r[2:-2]+'##') for r in map(''.join, out)]
    if boss:
        for r in range(1, 24): out[r] = list('#'*32 if r in (1, 23) else '##'+'.'*28+'##')
        low = {25: (4, 9, 22, 27), 50: (2, 7, 24, 29), 75: (5, 10, 21, 26), 100: (2, 6, 25, 29)}[n]
        for a, b in (low[:2], low[2:]):
            for c in range(a, b+1): out[18][c] = '#'
        if n == 75:
            for c in range(14, 18): out[19][c] = '#'
    # the axolotl needs two tiles to fall through: a way one tile wide is made wider
    for r in range(2, 23):
        for c in range(2, 30):
            if out[r][c] == '.' and out[r][c-1] == out[r][c+1] == '#' and out[r-1][c] == out[r+1][c] == '.':
                for x in ((c+1, c-1) if c < 16 else (c-1, c+1)):
                    if 2 <= x < 30 and out[r-1][x] == out[r+1][x] == '.': out[r][x] = '.'; break
    rock = [[c == '#' for c in r] for r in out]
    def stands(r, c): return 2 <= r < 23 and 2 < c < 29 and rock[r+1][c] and not rock[r][c] and not rock[r-1][c]
    used = set()
    def settle(r, c, walks):
        """The nearest place where it can be."""
        spots = [(abs(y-r)*2+abs(x-c), y, x) for y in range(3, 23) for x in range(3, 29) if (stands(y, x) if walks else not rock[y][x] and not rock[y-1][x] and not rock[y+1][x]) and all(abs(y-v)+abs(x-w) > 2 for v, w in used)]
        _, y, x = min(spots); used.add((y, x)); return y, x
    py, px = settle(22, 4, True); foes = []
    if not boss:
        for o in m['layers'][1]['objects']:
            k = KIND[o['properties'][0]['value']]; r = min(24, int(o['y']//25)); foes.append([k, 1+min(range(23), key=lambda i: (abs(keep[i]-r), i)), min(28, max(3, int(o['x']//25)))])
        while len(foes) > 6:
            most = Counter(f[0] for f in foes).most_common(1)[0][0]; same = [f for f in foes if f[0] == most]; foes.remove(same[len(same)//2])
        # the axolotl begins far from them
        foes = [(k, *settle(r if k != 'j' else r, c, k != 'j')) for k, r, c in foes]
        far = lambda y, x: min(abs(y-r)+abs(x-c) for _, r, c in foes)
        if far(py, px) < 8:
            used.discard((py, px)); _, py, px = max((min(far(y, x), 9)*4+y, y, x) for y in range(12, 23) for x in range(3, 29) if stands(y, x) and (y, x) not in used); used.add((py, px))
    spots = [(min(abs(y-py)+abs(x-px), 20)+min([9]+[abs(y-r)+abs(x-c) for _, r, c in foes]), y, x) for y in range(4, 23) for x in range(4, 28) if stands(y, x) and (y, x) not in used]
    _, ty, tx = max(spots)
    for k, r, c in foes: out[r][c] = k
    out[py][px] = 'P'; out[ty][tx] = 'T'
    open_ = [c for c in (16, 8, 24, 12, 20) if not rock[2][c] and not rock[3][c]]; gather = open_[n//5 % len(open_)] if open_ else 16
    look = LOOK[p['rock']]+5*((n-1)//5 % 4); sparks = (130 if boss else 220) if boss or 'bolt' in p.get('bubbles', '') else 0
    return [f'{n} gather={gather} look={look} sparks={sparks}'+(f' boss={n//25}' if boss else '')]+[''.join(r) for r in out]
if __name__ == '__main__':
    o = ['; Made by convert.py out of the caves of the whole game. As caves.txt, and', '; p pufferfish, j jellyfish, which needs no floor.']
    for n in range(1, 101): o += ['']+cave(n)
    open(HERE+'/hundred.txt', 'w', newline='\n').write('\n'.join(o)+'\n')
