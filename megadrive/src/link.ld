SECTIONS {
  .text 0 : { build/boot.o(.text) *(.text .text.* .rodata .rodata.*) }
  .blob 0x20000 : { *(.blob) }
  .bss 0xff0000 (NOLOAD) : { *(.data .bss COMMON) }
}
