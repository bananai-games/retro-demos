# compiles the demo with devkitPPC; run by build.py inside WSL, in this folder
. ../tools/gc/env.sh
set -e
F="-DGEKKO -mogc -mcpu=750 -meabi -mhard-float -O3 -ffast-math -Wall -Wno-misleading-indentation -I$DEVKITPRO/libogc/include"
for f in main song; do powerpc-eabi-gcc $F -c src/$f.c -o build/$f.o & done
powerpc-eabi-gcc $F -c src/data.S -o build/data.o
wait
powerpc-eabi-gcc $F -o build/demo.elf build/main.o build/song.o build/data.o -L$DEVKITPRO/libogc/lib/cube -logc -lm
elf2dol build/demo.elf build/demo.dol
powerpc-eabi-size build/demo.elf
