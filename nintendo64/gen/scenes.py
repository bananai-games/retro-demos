"""The whole demo: its scenes in order, each in a file of its own, and the solids and words they share."""
import os
ALL = [__import__(f'scene{k}') for k in range(1, 7) if os.path.exists(f'gen/scene{k}.py')]
STARTS = [sum(m.BARS for m in ALL[:k]) for k in range(len(ALL)+1)]
WORDS = list(dict.fromkeys(w for m in ALL for *_, w in m.WORDS))
class Once(dict):
    """The same name may come twice only for the same thing."""
    def __setitem__(s, k, m): assert k not in s or len(s[k].f) == len(m.f), k; super().__setitem__(k, m)
def solids(which=ALL):
    S = Once()
    for m in which: m.solids(S)
    return S
