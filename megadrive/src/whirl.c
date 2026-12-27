/* The whirlpool. 160x104 dots, each looked up in a weave of 64x64 by a list of moves
   the converter wrote: the picture's shape is in the list, its motion in where the
   weave begins. A picture takes three of the television's; two are drawn in RAM and
   two shown from video memory, in turn. Lines are shown twice by the lines' interrupt. */
typedef struct { u16 set; s16 rx, ry, gx, gy; u8 rframe, giant, flip, table, du, dv; } Whirl;
#define PAGE 16640
static u16 page, part_; static u8 *volatile upload; static u16 lists[2][112];
static u16 wr_shown, wr_buf;
static u16 wr_set, wr_frame;
static void whirl_hook(void) {
    /* 60 times a second: figures, colours, a third of the picture */
    /* the first eight lines are black anyway: with the picture off they too serve to copy */
    reg(1, 0x34); reg(10, 1); dma(sat, 0xf400, 400, TO_VRAM); dma(ROM(u8, WHIRLSETS)+(u32)wr_set*128, 0, 128, TO_CRAM);
    if (upload) {
        static const u16 size[3] = {4096, 6272, 6272}; u16 a = part_ == 0 ? 0 : part_ == 1 ? 4096 : 10368;
        dma(upload+a, (page ^ 1)*PAGE+a, size[part_], TO_VRAM);
        if (part_ == 0 && wr_frame != wr_shown) { wr_shown = wr_frame; wr_buf ^= 1; dma((void *)ROM(u32, RIDERS)[wr_shown], wr_buf ? 1688*32 : 0xf800, 2048, TO_VRAM); }
        if (++part_ == 3) { part_ = 0; page ^= 1; upload = 0; }
    }
    u16 v = LINE, gone = v < 100 ? v >> 1 : 0; const u16 *l = lists[page]+(gone ? gone-1 : 0);      /* lines gone by: one interrupt is waiting for them all */
    sky = l+1; CTRL32 = 0x40000010UL; *(volatile u32 *)0xc00000 = (u32)*l << 16 | *l; reg(1, 0x74);
}
static void whirl_later(void) {
    u16 t = beats-from; if (t >= WHIRL_LEN) t = WHIRL_LEN-1;
    const Whirl *s = ROM(Whirl, WHIRLS)+t; wr_set = s->set; wr_frame = s->rframe;
    FIGURES
    u16 tr = 0xc000 | (wr_buf ? 1688 : 1984); s16 y = s->ry;
    for (u16 k = 0; k < 4; k++) PUT(s->rx+(k & 1)*32, y+(k >> 1)*32, 15, tr+k*16)
    if (s->giant != 255) giant(s->gx, s->gy, s->giant ? OPEN : SHUT, s->flip, 0x6000 | (s->giant ? 1364 : 1040));
    ENDFIGURES
}
extern void hrow(void);
static void whirl(void) {
    dark(); reg(2, 0x38); reg(4, 7); reg(5, 0x7a); reg(13, 0x3c);
    const Giant *g = ROM(Giant, GIANTS);
    for (u16 k = 0; k < 2; k++) for (u16 h = 0; h < 2; h++) load(g[k ? OPEN : SHUT].half[h], (1040+k*324)*32+h*5184, 5184);
    for (u16 r = 0; r < 26; r++) { at(0xe000+r*128); for (u16 c = 0; c < 40; c++) DATA = r*40+c; }
    for (u16 r = 26; r < 32; r++) { at(0xe000+r*128); for (u16 c = 0; c < 64; c++) DATA = BLANK; }
    /* cell 0 is a piece of picture here, so the empty lines have a cell of their own */
    at(BLANK*32); for (u16 i = 0; i < 16; i++) DATA = 0;
    for (u16 r = 0; r < 26; r++) { at(0xe000+r*128+80); for (u16 c = 40; c < 64; c++) DATA = BLANK; }
    for (u16 p = 0; p < 2; p++) for (u16 i = 0; i < 112; i++) lists[p][i] = ((i < 4 || i >= 107 ? 216 : p*104+i-4)-i*2) & 1023;
    page = part_ = 0; upload = 0; wr_shown = 255; wr_buf = 0;
    DONE reg(0, 0x14); reg(1, 0x74); wr_set = 0; later = whirl_later; light(hrow, lists[0]+1, whirl_hook);
    u8 *mine = (u8 *)arena; u16 k = 0;
    SCENE(0, WHIRL_LEN) {
        const Whirl *s = ROM(Whirl, WHIRLS)+t;
        run(ROM(u32, WHIRLCODE)[s->table], ROM(u8, WEAVE)+32768+s->du+(u16)s->dv*128, mine+(k ? PAGE : 0));
        while (upload) ;
        DONE upload = mine+(k ? PAGE : 0); k ^= 1; pictures++;
    }
    while (upload) ;
}
