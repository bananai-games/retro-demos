"""python build.py: build/, what the console starts from and its cartridge, 2 MB, from src/ and build/assets.bin."""
import subprocess, os, struct, sys
HERE = os.path.abspath('.').replace('\\', '/'); HERE = '/mnt/'+HERE[0].lower()+HERE[2:]
BOOT, CARTRIDGE = 'mpr-17933.bin', 'mpr-18811-mx.ic1'        # the names the emulator looks for; what is in them is ours
def m68k():
    B = os.path.abspath('../tools/sgdk/bin')+'/'; E = {**os.environ, 'PATH': B+os.pathsep+os.environ['PATH']}
    subprocess.run([B+'gcc', '-m68000', '-O2', '-fomit-frame-pointer', '-ffreestanding', '-fno-builtin', '-nostdlib', '-Ibuild', '-Wall', '-c', 'src/ear.c', '-o', 'build/ear.o'], check=True, env=E)
    subprocess.run([B+'ld', '-T', 'src/ear.ld', '-o', 'build/ear.elf', 'build/ear.o'], check=True, env=E); subprocess.run([B+'objcopy', '-O', 'binary', 'build/ear.elf', 'build/ear.bin'], check=True, env=E); return open('build/ear.bin', 'rb').read()
def cartridge(first=0):
    p = open('build/demo.bin', 'rb').read(); a = open('build/assets.bin', 'rb').read(); assert len(p) <= 0xfff0, len(p)
    b = p.ljust(0xfff0, b'\0')+struct.pack('>I', first)+b'\0'*12+a; assert len(b) <= 1 << 21, (len(b), 'more than 2 MB'); return b.ljust(1 << 21, b'\0'), len(b)
if __name__ == '__main__':
    subprocess.run(['wsl.exe', '--', 'sh', HERE+'/make.sh', 'boot'], check=True)
    open('build/'+BOOT, 'wb').write(open('build/boot.bin', 'rb').read().ljust(1 << 19, b'\0'))
    b, n = cartridge(); open('build/'+CARTRIDGE, 'wb').write(b); print('cartridge', n//1024, 'KB of 2048')
