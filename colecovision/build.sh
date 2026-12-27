#!/bin/sh
# Makes build/demo.col, a MegaCart of 128 KB, and build/bios.rom, our own start
# for an emulator (Coleco's is not used). FROM=24 ./build.sh begins at a bar.
set -e
cd "$(dirname "$0")"; B="/c/Program Files/SDCC/bin"; PATH="$B:$PATH"; mkdir -p build
[ -n "$ART" ] && python -I gen/song.py && python -I gen/make.py
"$B/sdasz80" -o build/crt0.rel src/crt0.s
"$B/sdasz80" -o build/voxel.rel src/voxel.s
O="-mz80 --opt-code-speed --max-allocs-per-node 4000 -DFROM=${FROM:-0} -DALL $DEF"
pids=""; rels=""; segs=""
for f in src/*.c; do n=$(basename $f .c)
	case $n in sea) s='--codeseg BANK3 --constseg BANK3';; solids) s='--codeseg BANK4 --constseg BANK4';; city) s='--codeseg BANK5 --constseg BANK5';; finale) s='--codeseg BANK6 --constseg BANK6';; bank*) s="--codeseg BANK${n#bank} --constseg BANK${n#bank}"; segs="$segs -Wl-b_BANK${n#bank}=0x${n#bank}C000";; *) s="";; esac
	"$B/sdcc" $O $s -c $f -o build/$n.rel & pids="$pids $!"; rels="$rels build/$n.rel"
done
for p in $pids; do wait $p; done
segs=$(echo "$segs" | sed 's/0x0C000/0x1C000/;s/BANK1=0x1C000/BANK1=0x2C000/;s/BANK2=0x2C000/BANK2=0x3C000/;s/BANK3=0x3C000/BANK3=0x4C000/;s/BANK4=0x4C000/BANK4=0x5C000/;s/BANK5=0x5C000/BANK5=0x6C000/;s/BANK6=0x6C000/BANK6=0x7C000/')
"$B/sdcc" -mz80 --no-std-crt0 --code-loc 0x8060 --data-loc 0x7000 $segs -o build/demo.ihx build/crt0.rel $rels build/voxel.rel
python -I pack.py
