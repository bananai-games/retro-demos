! What the console runs first, in the place of its maker's own program: both processors start here.
! The first copies the demo from here to memory and jumps there; the second waits to be called.
	.section .text
	.long	start, 0x06004000, start, 0x06004000	! switched on, and reset: where from, and the stack
	.org	0x400
	.align	2
start:	mov.l	bcr1, r0
	mov.l	@r0, r1			! bit 15 tells the second processor from the first
	mov.l	mask, r2
	tst	r2, r1
	bf	second
	mova	bus, r0			! the memory's own settings
	mov	r0, r3
	mov.l	bcr1, r4
	mov	#7, r5
1:	mov.l	@r3+, r1
	mov.l	r1, @r4
	dt	r5
	bf/s	1b
	add	#4, r4
	mov.l	from, r3
	mov.l	to, r4
	mov.l	many, r5
2:	mov.l	@r3+, r1
	mov.l	r1, @r4
	dt	r5
	bf/s	2b
	add	#4, r4
	mov.l	to, r0
	mov.l	stack, r15
	jmp	@r0
	nop
second:	mov.l	stack2, r15		! main() writes where to go, then switches this one on
	mov.l	where, r0
	mov.l	@r0, r0
	jmp	@r0
	nop
	.align	2
bcr1:	.long	0xffffffe0
mask:	.long	0x8000
from:	.long	0x20001000		! behind this program, in the same memory
to:	.long	0x06004000
many:	.long	0x4000			! 64 KB
stack:	.long	0x06004000
stack2:	.long	0x06002000
where:	.long	0x26000ffc
bus:	.long	0xa55a03f1, 0xa55a00fc, 0xa55a5555, 0xa55a0070, 0xa55a0008, 0xa55a0000, 0xa55a0036
