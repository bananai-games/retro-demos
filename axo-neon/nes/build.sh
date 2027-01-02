#!/bin/sh
# Makes build/axo-neon.nes. N=1000: quicker to compile, slower to run. FROM=4: begins at that
# cave, counted from 0. FILM=file SEED=2: one that plays by itself what core/play.c (-DPLAYERS=2) wrote.
set -e
cd "$(dirname "$0")"; PATH="/c/Program Files/SDCC/bin:$PATH"; mkdir -p build
python gen/data.py > build/data.log || { cat build/data.log; exit 1; }
D="-DPLAYERS=2 -DFROM=${FROM:-0}"
[ -n "$FILM" ] && python gen/film.py "$FILM" "$((23089 + ${SEED:-2}))" && D="$D -DFILM"
c() { sdcc -mmos6502 --opt-code-speed --max-allocs-per-node ${N:-3000} -I../core -Ibuild -Isrc $D $4 -S $2 -o build/$1.asm && python gen/zero.py $1 $3 >> build/data.log && sdas6500 -plosgff build/$1.rel build/$1.asm; }
F="--codeseg HOME --constseg HOME"; pids=""
c game ../core/game.c 28 & pids="$pids $!"; c main src/main.c 0 "$F" & pids="$pids $!"; c show src/show.c 0 "$F" & pids="$pids $!"; c sound src/sound.c 0 "$F" & pids="$pids $!"
for p in $pids; do wait $p; done
! grep -l "^__xinit" build/main.asm build/show.asm build/sound.asm build/game.asm || { echo "a variable with a first value would be in the ROM"; exit 1; }
sed "s/FIGS/$(sed -n 's/#define CHR_FIGURES //p' build/data.h)/g" src/start.s > build/start_.s
sdas6500 -plosgff build/start.rel build/start_.s; sed 's/\.area CODE/.area HOME/' src/lib.s > build/lib_.s; sdas6500 -plosgff build/lib.rel build/lib_.s
sdld -n -i -m -w -b ZP=0x0001 -b OSEG_main=0xF5 -b OSEG_show=0xF5 -b OSEG_sound=0xF5 -b OSEG_game=0xF7 -b BSS=0x6000 -b HOME=0xC000 -b CODE=0x8000 build/axo-neon.ihx build/start.rel build/lib.rel build/main.rel build/show.rel build/sound.rel build/game.rel
grep "^ZP\|^OSEG\|^BSS\|^HOME\|^CODE\|^RODATA" build/axo-neon.map
python gen/pack.py $OUT
