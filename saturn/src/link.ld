ENTRY(_start)
SECTIONS {
	. = 0x06004000;
	.text : { *(.first) *(.text*) *(.rodata*) . = ALIGN(4); *(.data*) . = ALIGN(4); }
	.bss : { _bss_at = .; *(.bss*) *(COMMON) . = ALIGN(16); _bss_end = .; }
}
