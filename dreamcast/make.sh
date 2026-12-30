# compiles src/main.c with KallistiOS; run by build.py inside WSL, in this folder
. ../tools/dc/kos/environ.sh
set -e
kos-cc -O3 $1 -std=gnu17 -Wall -Wno-unused-function -o build/demo.elf src/main.c -lm
sh-elf-objcopy -R .stack -O binary build/demo.elf build/demo.bin
ls -l build/demo.bin
