"""python build.py [code]: the whole demo, build/demo.elf; "code" keeps the scene and the song as they are."""
import os, subprocess, sys
P = [] if "code" in sys.argv else [subprocess.Popen([sys.executable, q]) for q in ("gen/data.py", "gen/song2.py")]
if any([q.wait() for q in P]): sys.exit(1)
subprocess.run([sys.executable, "gen/micro.py"], check=True, stdout=subprocess.DEVNULL)
here = subprocess.run(["wsl", "-e", "wslpath", "-a", os.getcwd().replace(chr(92), "/")], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(["wsl", "-e", "bash", "-c", f'cd "{here}" && CLOCKS={"-DCLOCKS" if "clocks" in sys.argv else ""} bash make.sh'], check=True)
