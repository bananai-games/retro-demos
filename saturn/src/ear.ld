SECTIONS { . = 0x1000; .text : { *(.first) *(.text*) *(.rodata*) *(.data*) *(.bss*) } /DISCARD/ : { *(.comment) *(.eh_frame*) } }
