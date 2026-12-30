SECTIONS {
 . = 0xfffc0000; .flash0 : { *(.text.start) } . = ALIGN(16);
 _flash = .;
 .ram 0x200000 : AT(_flash) { _ram = .; *(EXCLUDE_FILE(*start.o) .text EXCLUDE_FILE(*start.o) .text.* .rodata .rodata.* .data .data.*) . = ALIGN(4); _end = .; }
 _words = (_end-_ram)/4;
 .bss (NOLOAD) : AT(ADDR(.bss)) { _bss = .; *(.bss .bss.* COMMON) . = ALIGN(4); _bss_words = (. - _bss)/4; }
 .real 0xffffff00 : AT(0xffffff00) { *(.text.real) }
 .reset 0xfffffff0 : AT(0xfffffff0) { *(.text.reset) }
 /DISCARD/ : { *(.note* .comment .eh_frame*) }
}
