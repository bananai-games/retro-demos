# what the demo carries with it
    .macro keep name, path
    .balign 128
    .global \name
\name: .incbin "\path"
    .balign 4
    .global \name\()_size
\name\()_size: .word \name\()_size-\name
    .endm
    .data
    keep blob, "build/scene.bin"
    keep tune, "build/song.bin"
    keep song_irx, "build/song.irx"
    keep libsd_irx, "build/libsd.irx"
    .balign 128
