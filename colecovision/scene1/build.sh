#!/bin/sh
# and build/bios.rom, our own start for an emulator (Coleco's is not used).
set -e
cd "$(dirname "$0")"; B="/c/Program Files/SDCC/bin"; PATH="$B:$PATH"
"$B/sdasz80" -o build/crt0.rel src/crt0.s
"$B/sdcc" -mz80 --opt-code-speed --max-allocs-per-node 8000 -c src/main.c -o build/main.rel
"$B/sdcc" -mz80 --no-std-crt0 --code-loc 0x8060 --data-loc 0x7000 -o build/demo.ihx build/crt0.rel build/main.rel
python -I pack.py
