| A console's own program, ours: it wakes the machine and gives it to the cartridge.
| Nothing of SNK's is in it. Only an emulator needs it: a real console has its own.
	.text
	.long 0x10f300, 0xc00402
	.rept 30
	.long 0xc0040e
	.endr
	.org 0x402
	jmp wake
	jmp wake
	rte
	.org 0x420
wake:	move.w #0x2700,%sr
	move.b %d0,0x300001
	move.b %d0,0x3a0013		| the cartridge's own first lines from here on
	move.b #0,0x380001
	move.w #7,0x3c000c
	move.b #2,0x10fdae
	jmp 0x122
