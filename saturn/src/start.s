	.section .first,"ax"
	.global	_start
_start:	mov.l	bss, r0			! nothing in the variables
	mov.l	end, r1
	mov	#0, r2
1:	mov.l	r2, @r0
	add	#4, r0
	cmp/hs	r1, r0
	bf	1b
	mov.l	main, r0
	jmp	@r0
	nop
	.align	2
bss:	.long	_bss_at
end:	.long	_bss_end
main:	.long	_main
	.text
	.global	_on_blank, _fault
	.align	2
_on_blank:				! every television picture: one more
	mov.l	r0, @-r15
	mov.l	r1, @-r15
	mov.l	beat, r0
	mov.l	@r0, r1
	add	#1, r1
	mov.l	r1, @r0
	mov.l	ear, r0			! and the sound processor is told
	mov.w	r1, @r0
	mov.l	open, r1		! every interrupt shuts the door behind it
	mov.l	gate, r0
	mov.l	r1, @r0
	mov.l	@r15+, r1
	mov.l	@r15+, r0
	rte
	nop
	.align	2
_fault:	mov.l	place, r0		! something went wrong: where, for check.py, and stop
	mov.l	@r15, r1
	mov.l	r1, @r0
1:	bra	1b
	nop
	.align	2
place:	.long	0x26000ff8
beat:	.long	_beat
ear:	.long	0x25a00ffe
open:	.long	0xbffe
gate:	.long	0x25fe00a0
