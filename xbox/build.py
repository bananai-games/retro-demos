"""python build.py: build/flash.bin, what starts the console and the demo, and build/demo.iso, the disc it reads; "code": only the
first; "data": only the second; "2 5": of the scenes only those; "song": the song too; "cast": all is made again, the characters too."""
import os, subprocess, sys
A = sys.argv[1:]; run = lambda *q: subprocess.run([sys.executable, *q], check=True)
if 'code' not in A: run('gen/data.py', *A)
if 'data' not in A: run('gen/vsh.py'); here = subprocess.run(['wsl', '-e', 'wslpath', '-a', os.getcwd().replace(chr(92), '/')], capture_output=True, text=True, check=True).stdout.strip(); subprocess.run(['wsl', '-e', 'bash', '-c', f'cd "{here}" && bash make.sh'], check=True)
