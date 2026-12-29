# Run by build.py inside Linux (WSL): the SH-2's compiler lives there.
set -e
cd "$(dirname "$0")"; P=$PWD/../tools/sh/usr/bin; PATH=$P:$PATH; export PATH
[ "$1" = boot ] && { sh-elf-as --big -o build/boot.o src/boot.s; sh-elf-ld -EB -Ttext 0 -e 0 -o build/boot.elf build/boot.o; sh-elf-objcopy -O binary -j .text build/boot.elf build/boot.bin; }
sh-elf-as --big -o build/start.o src/start.s
sh-elf-gcc -m2 -mb -O2 -fomit-frame-pointer -ffreestanding -fno-builtin -Wall -Wno-main -Ibuild -c src/main.c -o build/main.o
sh-elf-gcc -m2 -mb -nostdlib -T src/link.ld -Wl,-Map,build/demo.map -o build/demo.elf build/start.o build/main.o -lgcc
sh-elf-objcopy -O binary build/demo.elf build/demo.bin
sh-elf-size build/demo.elf | tail -1
