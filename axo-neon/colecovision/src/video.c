#include "video.h"
#include "sound.h"
volatile u8 blank; u8 spr[164], spr_n, slow; u8 *g_from; u16 g_n;
void bank(u8 n) { (void)*(volatile u8 *)(0xFFF8 + n); }
void reg(u8 r, u8 v) { VC = v; VC = r | 0x80; }
void at(u16 a) { VC = (u8)a; VC = (u8)(a >> 8) | 0x40; }
/* While the picture is drawn the chip takes a byte every 28.6 T at best. */
void copy(void) __naked {
__asm
	ld hl, (_g_from)
	ld bc, (_g_n)
1$:	ld a, (hl)
	out (0xBE), a
	inc hl
	dec bc
	ld a, b
	or c
	jr nz, 1$
	ret
__endasm; }
void load(u16 to, const u8 *p, u16 n) { at(to); g_from = (u8 *)p; g_n = n; copy(); }
void fill(u16 to, u8 v, u16 n) { at(to); while (n--) VD = v; }
void sprites_up(void) __naked {
__asm
	xor a
	out (0xBF), a
	ld a, #0x5B
	out (0xBF), a
	ld hl, #_spr
	ld a, (_spr_n)
	ld b, a
	ld c, #0xBE
	ld a, (_slow)
	or a
	jr nz, 2$
1$:	.rept 8
	outi
	.endm
	jp nz, 1$
	ret
2$:	outi
	nop
	jr nz, 2$
	ret
__endasm; }
static u8 c_l, c_h, c_n;
static void cells_go(void) __naked {
__asm
	ld a, (_c_l)
	ld l, a
	out (0xBF), a
	ld a, (_c_h)
	ld h, a
	or a, #0x40
	out (0xBF), a
	ld a, h
	add a, #0x20
	ld h, a
	ld a, (_c_n)
	ld b, a
	ld c, #0xBE
1$:	outi
	nop
	jr nz, 1$
	ret
__endasm; }
void cells(u8 row, u8 col, u8 n) { c_l = col << 3; c_h = row; c_n = n << 3; cells_go(); }

void block(u8 row, u8 col, u8 n, u8 high) { c_l = col << 3; c_h = row; c_n = n << 3; do { cells_go(); c_h++; } while (--high); }

/* Three columns of sixteen bytes. In the canvas the next byte down is the next
   address, but for every eighth, which is a row of tiles (256) further on. */
static const u8 *r_from; static u8 *r_to, r_more;
static void ring_go(void) __naked {
__asm
	ld de, (_r_from)
	ld hl, (_r_to)
	ld a, l
	and a, #7
	ld c, a			; rows of the first tile that are not its
	ld a, #3
1$:	.db 0x08		; ex af, af
	push hl
	ld a, #8
	sub a, c
	ld b, a
2$:	ld a, (de)
	xor a, (hl)
	ld (hl), a
	inc de
	inc l
	djnz 2$
	ld a, l
	sub a, #8
	ld l, a
	inc h
	.rept 7
	ld a, (de)
	xor a, (hl)
	ld (hl), a
	inc de
	inc l
	.endm
	ld a, (de)
	xor a, (hl)
	ld (hl), a
	inc de
	ld a, (_r_more)
	add a, c
	jr z, 4$
	ld b, a
	ld a, l
	sub a, #7
	ld l, a
	inc h
3$:	ld a, (de)
	xor a, (hl)
	ld (hl), a
	inc de
	inc l
	djnz 3$
4$:	pop hl
	ld a, l
	add a, #8
	ld l, a
	.db 0x08		; ex af, af
	dec a
	jr nz, 1$
	ret
__endasm; }
void ring(const u8 *shape, u8 *to, u8 more) { r_from = shape; r_to = to; r_more = more; ring_go(); }

static u8 b_row, b_col, b_n; static const u8 *b_from;
static void giant_go(void) __naked {
__asm
	ld hl, (_b_from)
	ld a, (_b_row)
	ld d, a
	ld a, (_b_col)
	ld e, a
	ld a, (_b_n)
	ld c, a
1$:	ld a, e
	out (0xBF), a
	ld a, d
	or a, #0x40
	out (0xBF), a
	ld b, #72
	push bc
	ld c, #0xBE
2$:	outi
	nop
	jr nz, 2$
	pop bc
	inc d
	dec c
	jr nz, 1$
	ret
__endasm; }
void giant_rows(const u8 *from, u8 row, u8 col, u8 n) { b_from = from; b_row = row; b_col = col << 3; b_n = n; giant_go(); }

/* To the bank of the tunes and back. */
u8 fx, fx_age, fx_rank;
void play(u8 n) { bank(BANK_TUNES); play_(n); bank(BANK_REST); }
void quiet(void) { bank(BANK_TUNES); quiet_(); bank(BANK_REST); }
void sound(void) { bank(BANK_TUNES); sound_(); bank(BANK_REST); }
void hold(u8 on) { bank(BANK_TUNES); hold_(on); bank(BANK_REST); }
/* One at a time, and a better one is not cut by a lesser. */
void noise(u8 n) { if (n >= fx_rank) { fx = n; fx_rank = n; fx_age = 0; } }
