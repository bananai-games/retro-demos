"""python build.py: build/mpr-17933.bin, what the console starts from: our own program, from src/ and build/assets.h. The disc is gen/assets.py's."""
import subprocess, os, struct, sys
HERE = os.path.abspath('.').replace('\\', '/'); HERE = '/mnt/'+HERE[0].lower()+HERE[2:]
BOOT = 'mpr-17933.bin'       # the name the emulator looks for; what is in it is ours
def m68k():
    B = os.path.abspath('../tools/sgdk/bin')+'/'; E = {**os.environ, 'PATH': B+os.pathsep+os.environ['PATH']}
    subprocess.run([B+'gcc', '-m68000', '-O2', '-fomit-frame-pointer', '-ffreestanding', '-fno-builtin', '-nostdlib', '-Ibuild', '-Wall', '-c', 'src/ear.c', '-o', 'build/ear.o'], check=True, env=E)
    subprocess.run([B+'ld', '-T', 'src/ear.ld', '-o', 'build/ear.elf', 'build/ear.o'], check=True, env=E); subprocess.run([B+'objcopy', '-O', 'binary', 'build/ear.elf', 'build/ear.bin'], check=True, env=E); return open('build/ear.bin', 'rb').read()
def boot(first=0):
    """The memory the console starts from, 512 KB: how to begin, our program, and the picture to start at (30 a second)."""
    b, p = open('build/boot.bin', 'rb').read(), open('build/demo.bin', 'rb').read(); assert len(b) <= 0x1000 and len(p) <= 0x10000, (len(b), len(p)); return (b.ljust(0x1000, b'\0')+p).ljust(0x7fff0, b'\0')+struct.pack('>I', first)+b'\0'*12
if __name__ == '__main__':
    subprocess.run(['wsl.exe', '--', 'sh', HERE+'/make.sh', 'boot'], check=True); open('build/'+BOOT, 'wb').write(boot())
