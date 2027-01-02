"""caves.txt to C, for any console: python caves.py out.c"""
import sys, os
def read(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'caves.txt')):
    L = [l.rstrip('\n') for l in open(path, encoding='utf-8') if l.strip() and l[0] != ';']; C = []
    for i in range(0, len(L), 25):
        name, *w = L[i].split(); o = dict(gather='16', look='0', sparks='0', boss='0'); o.update((k.split('=')+['1'])[:2] for k in w)
        m = L[i+1:i+25]; c = {k: int(v) for k, v in o.items()}; c.update(name=name, map=m, foes=[], P=None, T=(0, 0))
        assert len(m) == 24 and all(len(r) == 32 for r in m), (name, [(n, len(r)) for n, r in enumerate(m) if len(r) != 32])
        for r in range(24):
            assert m[r][:2] == '##' == m[r][-2:], (name, r)
            for x, k in enumerate(m[r]):
                if k in '.#': continue
                assert m[r+1][x] == '#' and m[r-1][x] != '#', (name, r, k)
                if k == 'P': c['P'] = (x, r)
                elif k == 'T': c['T'] = (x, r)
                else: c['foes'].append((x, r, 'uc'.index(k)))
        assert c['P'] and len(c['foes']) <= 6; C.append(c)
    return C
def write(path):
    o = ['/* Made by caves/caves.py from caves.txt. */', '#include "game.h"', 'const Cave caves[CAVES] = {']
    for c in read():
        bits = ', '.join('{'+', '.join(str(int(''.join('01'[k == '#'] for k in r[a:a+8]), 2)) for a in (0, 8, 16, 24))+'}' for r in c['map'])
        f = ', '.join('{%d, %d, %d}' % p for p in c['foes']+[(0, 0, 255)]*(6-len(c['foes'])))
        o.append('\t/* %s */ {{%s},\n\t\t%d, %d, %d, %d, %d, %d, %d, %d, {%s}},' % (c['name'], bits, *c['P'], *c['T'], c['gather']*8, c['look'], c['sparks'], c['boss'], f))
    open(path, 'w', newline='\n').write('\n'.join(o)+'\n};\n')
if __name__ == '__main__': write(sys.argv[1])
