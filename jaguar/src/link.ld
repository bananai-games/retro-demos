SECTIONS {
	.head 0x800000 : { *(.head) }
	.text 0x802000 : { *boot.o(.text) . = ALIGN(4); }
	_data_rom = .;
	.data 0x5800 : AT(_data_rom) { _data = .; *(.text .text.* .rodata .rodata.*) . = ALIGN(4); *(.data .data.*) . = ALIGN(4); _data_end = .; }
	.bss : { _bss = .; *(.bss .bss.* COMMON) . = ALIGN(4); _bss_end = .; }
	/DISCARD/ : { *(.comment) *(.note*) }
}
