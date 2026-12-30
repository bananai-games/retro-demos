"""python build.py [code | 2 5]: the whole demo, the disc build/demo.gdi; "code" keeps the scenes as they are, numbers make only those."""
import os, subprocess, sys
if 'code' not in sys.argv: subprocess.run([sys.executable, 'gen/assets.py', *sys.argv[1:]], check=True)
here = subprocess.run(['wsl', '-e', 'wslpath', '-a', os.getcwd().replace('\\', '/')], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(['wsl', '-e', 'bash', '-c', f'cd "{here}" && bash make.sh'], check=True); subprocess.run([sys.executable, 'gen/disc.py'], check=True)
