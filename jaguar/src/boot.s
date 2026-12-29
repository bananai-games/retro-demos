| The cartridge's first words, the start, and the interrupt at the end of every picture.
	.section .head,"a"
	.org 0x400
	.byte 4,4,4,4			| 32 bits wide, the quickest the bus allows
	.long begin
	.long 0
	.section .text
	.globl begin
begin:	move #0x2700,%sr
	lea 0x4000,%sp
	move.l #0x00070007,%d0
	move.l %d0,0xF0210C		| big end first, for both processors
	move.l %d0,0xF1A10C
	lea _data,%a0
	lea _data_end,%a1
	lea _data_rom,%a2
1:	cmp.l %a1,%a0
	bhs 2f
	move.l (%a2)+,(%a0)+
	bra 1b
2:	lea _bss,%a0
	lea _bss_end,%a1
3:	cmp.l %a1,%a0
	bhs 4f
	clr.l (%a0)+
	bra 3b
4:	move.l #tick,0x100
	jsr start
5:	bra 5b
tick:	movem.l %d0-%d7/%a0-%a6,-(%sp)
	jsr vblank
	lsl #8,%d0			| the ones it saw, no others
	or #3,%d0
	move %d0,0xF000E0
	movem.l (%sp)+,%d0-%d7/%a0-%a6
	move #0,0xF000E2
	rte
	.globl gpu_code,gpu_code_end
	.align 4
gpu_code: .incbin "build/gpu.bin"
	.align 4
gpu_code_end:
	.globl dsp_code,dsp_code_end
dsp_code: .incbin "build/dsp.bin"
	.align 4
dsp_code_end:
	.globl assets
	.align 8
assets:	.incbin "build/assets.bin"
	.globl more
	.align 8
more:	.incbin "build/more.bin"
