#!/bin/sh
# Makes build/scene.bin. ART=1 paints assets/ again (it reads Axo Neon's, beside
# this repository), DATA=1 reads assets/ again.
set -e
cd "$(dirname "$0")"; B=../tools/sgdk/bin; mkdir -p build
[ -n "$ART" ] && python art/paint.py
[ -n "$ART$DATA" ] && python gen/convert.py
$B/gcc -B$B/ -m68000 -O2 -ffixed-a5 -fomit-frame-pointer -ffreestanding -fno-builtin -nostdlib -Wall -c src/main.c -o build/main.o
$B/gcc -B$B/ -m68000 -c src/boot.s -o build/boot.o
$B/ld -T src/link.ld -o build/scene.elf build/boot.o build/main.o ../tools/sgdk/lib/libgcc.a
$B/objcopy -O binary build/scene.elf build/scene.bin
python -I pack.py
