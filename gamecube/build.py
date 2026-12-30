"""python build.py [code]: build/demo.dol; "code" keeps scene and song as they are."""
import os, subprocess, sys
P = [] if "code" in sys.argv else [subprocess.Popen([sys.executable, q]) for q in ("gen/data.py", "gen/song.py")]
if any([q.wait() for q in P]): sys.exit(1)
here = subprocess.run(["wsl", "-e", "wslpath", "-a", os.getcwd().replace(chr(92), "/")], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(["wsl", "-e", "bash", "-c", f'cd "{here}" && bash make.sh'], check=True)
