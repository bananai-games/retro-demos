# compiles the demo into the console's flash ROM; run by build.py inside WSL, in this folder
set -e
F="-m32 -march=pentium3 -mfpmath=sse -O3 -ffast-math -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables -fno-tree-loop-distribute-patterns -nostdlib -Wall -Wno-misleading-indentation -Wno-main"
for f in main song disc; do gcc $F -c src/$f.c -o build/$f.o & done
gcc -m32 -c src/start.S -o build/start.o
wait
ld -m elf_i386 -T src/link.ld -o build/demo.elf build/start.o build/main.o build/song.o build/disc.o
objcopy -O binary --gap-fill 0xff build/demo.elf build/flash.bin
size build/demo.elf; stat -c %s build/flash.bin
