"""python sheet.py [first last] every: a picture every so many, in build/all.png."""
from shoot import *
a, b, k = [int(x) for x in sys.argv[1:4]]; c = console(); P = []
for n in range(1, b+1):
    c.run()
    if n >= a and (n-a) % k == 0: P.append(c.image())
print(len(P), sheet(P, 'build/all.png', 6, .8))
