"""python build.py [2 5]: build/demo.iso, the disc; with numbers only those scenes are made again; "code": none; "cast": what all share;
"song": the song."""
import os, subprocess, sys; sys.path.insert(0, 'gen')
A = sys.argv[1:]; data = subprocess.Popen([sys.executable, 'gen/data.py', *(["none"] if "code" in A or A == ["song"] else A)])
if not A or "song" in A: subprocess.run([sys.executable, 'gen/song.py'], check=True)
here = subprocess.run(["wsl", "-e", "wslpath", "-a", os.getcwd().replace(chr(92), "/")], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(["wsl", "-e", "bash", "-c", f'cd "{here}" && bash make.sh'], check=True)
if data.wait(): sys.exit(1)
import disc; disc.disc()
