"""python build.py [code] [3 5]: the disc, build/demo.iso; "code" keeps scenes and song as they are, numbers make only those scenes again."""
import os, subprocess, sys
N = [a for a in sys.argv[1:] if a.isdigit()]; P = [] if "code" in sys.argv else [subprocess.Popen([sys.executable, *q]) for q in (["gen/data.py", *N], ["gen/song2.py"])]
if any([q.wait() for q in P]): sys.exit(1)
subprocess.run([sys.executable, "gen/micro.py"], check=True, stdout=subprocess.DEVNULL)
here = subprocess.run(["wsl", "-e", "wslpath", "-a", os.getcwd().replace(chr(92), "/")], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(["wsl", "-e", "bash", "-c", f'cd "{here}" && CLOCKS={"-DCLOCKS" if "clocks" in sys.argv else ""} bash make.sh'], check=True)
subprocess.run([sys.executable, "gen/disc.py"], check=True)
