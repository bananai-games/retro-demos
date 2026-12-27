#!/bin/sh
# Makes build/demo.bin. ART=1 paints assets/ again (it reads Axo Neon's, beside
# this repository), DATA=1 reads assets/ again.
set -e
cd "$(dirname "$0")"; B=../tools/sgdk/bin; mkdir -p build
[ -n "$ART" ] && python art/paint.py && python art/paint2.py
[ -n "$ART$DATA" ] && python gen/convert.py
$B/gcc -B$B/ -m68000 -DFROM=${FROM:-0} -DONE=${ONE:-0} -O2 -ffixed-a5 -fomit-frame-pointer -ffreestanding -fno-builtin -nostdlib -Wall -c src/main.c -o build/main.o
$B/gcc -B$B/ -m68000 -c src/boot.s -o build/boot.o
$B/ld -T src/link.ld -o build/demo.elf build/boot.o build/main.o ../tools/sgdk/lib/libgcc.a
$B/objcopy -O binary build/demo.elf build/demo.bin
python -I pack.py
