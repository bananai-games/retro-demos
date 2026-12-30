/* The flash ROM, all of it ours: the processor wakes at the last sixteen bytes, goes to 32 bits, copies the program into the
   memory and starts it. Nothing of Microsoft's is here or is needed. */
.code32
.section .text.start,"ax"
.globl go
go: mov $0x10,%ax; mov %ax,%ds; mov %ax,%es; mov %ax,%ss; mov %ax,%fs; mov %ax,%gs
 mov $0x200000,%esp
 mov $_flash,%esi; mov $_ram,%edi; mov $_words,%ecx; cld; rep movsl
 mov $_bss,%edi; mov $_bss_words,%ecx; xor %eax,%eax; rep stosl
 mov %cr0,%eax; and $0x9fffffff,%eax; and $~4,%eax; or $2,%eax; mov %eax,%cr0
 mov %cr4,%eax; or $0x600,%eax; mov %eax,%cr4; fninit
 mov $main,%eax; call *%eax
1: hlt; jmp 1b
.code16
.section .text.real,"ax"
real: cli; lgdtl %cs:(gdtr-real+0xff00)
 mov %cr0,%eax; or $1,%al; mov %eax,%cr0; ljmpl $8,$go
.balign 8
gdt: .quad 0, 0x00cf9b000000ffff, 0x00cf93000000ffff
gdtr: .word 23; .long gdt
.section .text.reset,"ax"
 .byte 0xe9; .word 0xff00-0xfff3
 .fill 13,1,0
