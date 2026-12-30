# compiles the demo and what starts it with devkitPPC; run by build.py inside WSL, in this folder
. ../tools/gc/env.sh
set -e
F="-DGEKKO -mogc -mcpu=750 -meabi -mhard-float -O3 -ffast-math -Wall -Wno-misleading-indentation -I$DEVKITPRO/libogc/include"
for f in main song disc; do powerpc-eabi-gcc $F -c src/$f.c -o build/$f.o & done
powerpc-eabi-gcc $F -c src/data.S -o build/data.o
powerpc-eabi-gcc -mcpu=750 -meabi -msdata=none -Os -Wall -Wno-unused-parameter -ffreestanding -nostdlib -Wl,-Ttext=0x81200000,-e,first -Wl,--section-start=.first=0x81200000,-Ttext=0x81200100 src/boot.c -o build/boot.elf
powerpc-eabi-objcopy -O binary build/boot.elf build/boot.bin
wait
powerpc-eabi-gcc $F -o build/demo.elf build/main.o build/song.o build/disc.o build/data.o -L$DEVKITPRO/libogc/lib/cube -logc -lm
elf2dol build/demo.elf build/demo.dol
powerpc-eabi-size build/demo.elf build/boot.elf
