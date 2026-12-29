SECTIONS {
  .text 0 : { build/boot.o(.text) *(.text .text.* .rodata .rodata.*) }
  .bss 0x100000 (NOLOAD) : { *(.data .bss COMMON) }
}
