"""python build.py [code]: the whole demo, build/demo.elf; "code" keeps the assets as they are."""
import os, subprocess, sys
if 'code' not in sys.argv: subprocess.run([sys.executable, 'gen/assets.py'], check=True)
here = subprocess.run(['wsl', '-e', 'wslpath', '-a', os.getcwd().replace('\\', '/')], capture_output=True, text=True, check=True).stdout.strip()
subprocess.run(['wsl', '-e', 'bash', '-c', f'cd "{here}" && bash make.sh'], check=True)
