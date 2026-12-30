    .section .rodata
    .balign 32
    .globl scenes, rows, song
scenes: .incbin "build/scenes.bin"
    .balign 32
rows:   .incbin "build/rows.bin"
    .balign 32
song:   .incbin "build/song.bin"
    .balign 32
