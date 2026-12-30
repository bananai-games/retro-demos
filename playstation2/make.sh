# compiles the demo with ps2dev; run by build.py inside WSL, in this folder
. ../tools/ps2/env.sh
set -e
I="-D_IOP -fno-builtin -G0 -Os -Wall -msoft-float -mno-explicit-relocs -I$PS2SDK/iop/include -I$PS2SDK/common/include -Iiop -Ibuild"
{ echo '#include "irx_imports.h"'; cat iop/imports.lst; } > build/imports.c
printf '#include <irx.h>\n#include <libsd.h>\n#include <sysclib.h>\n#include <thbase.h>\n#include <vblank.h>\n' > build/irx_imports.h
mipsel-none-elf-gcc $I -c iop/song.c -o build/song.o
mipsel-none-elf-gcc $I -fno-toplevel-reorder -c build/imports.c -o build/imports.o
mipsel-none-elf-gcc $I -T$PS2SDK/iop/startup/linkfile -o build/song.elf build/song.o build/imports.o -nostdlib -dc -r
mipsel-none-elf-strip --strip-unneeded --remove-section=.pdr --remove-section=.comment --remove-section=.mdebug.abi32 --remove-section=.gnu.attributes -o build/song.strip build/song.elf
iopfixup --rb --irx1 --allow-zero-text -o build/song.irx build/song.strip
cp $PS2SDK/iop/irx/libsd.irx build/libsd.irx
dvp-as build/micro.vsm -o build/micro.o
mips64r5900el-ps2-elf-gcc -D_EE -G0 -O3 $CLOCKS -ffast-math -Wall -Wno-misleading-indentation -I$PS2SDK/ee/include -I$PS2SDK/common/include -Ibuild -c src/main.c -o build/main.o
mips64r5900el-ps2-elf-gcc -G0 -c src/data.S -o build/data.o
mips64r5900el-ps2-elf-gcc -T$PS2SDK/ee/startup/linkfile -L$PS2SDK/ee/lib -Wl,-zmax-page-size=128 -o build/demo.elf build/main.o build/data.o build/micro.o -lcdvd -lgraph -lpatches -lm -lkernel
mips64r5900el-ps2-elf-nm build/demo.elf | grep ' talk$' > build/talk.txt
ls -l build/demo.elf build/song.irx
