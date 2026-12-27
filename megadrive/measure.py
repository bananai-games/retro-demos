"""Late pictures, and the line of the picture at which each part of the work ends:\nafter the DMA, after song and colours, after the waves, at the end."""
import sys; sys.path.insert(0,'.')
from shoot import *; import subprocess
c=Console('build/scene.bin'); sym={l.split()[-1]:int(l.split()[0],16) for l in subprocess.run(['../tools/sgdk/bin/nm.exe','build/scene.elf'],capture_output=True,text=True).stdout.splitlines() if len(l.split())==3}
a=sym['line']&65535; R=[]; was=0; L=[]
for n in range(1,1345):
    c.run(); R.append([c.ram(a+2*i) for i in range(4)]); v=c.ram(sym['late']&65535)
    if v!=was: L.append(n); was=v
R=np.array(R); print('late',L)
print(np.median(R,0)[[0,3,2,1]], R.max(0)[[0,3,2,1]])
