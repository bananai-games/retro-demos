/* The sign. Every line says which line of each plane it shows: that folds the sign,
   and lays it and the sky upside down on the water, in shadow. */
typedef struct { u16 set; s16 cy, inv, sway, wob, x; } Sign;
static u32 *lines_;
static void name_hook(void) {
    reg(10, 0); reg(12, 0x81);
    if (ready) { dma(hs, 0xdc00, 896, TO_VRAM); dma(pal, 0, 128, TO_CRAM); sky = lines_+1; ready = 0; }
    CTRL32 = 0x40000010UL; *(volatile u32 *)0xc00000 = ((const u32 *)sky)[-1];      /* the first line's own */
}
#define SHORE 150
static void name(void) {
    dark(); PICTURE(NIGHT); PICTURE(SIGN); map(NIGHT_M, 0xe000, 32, 19, 2); map(SIGN_M, 0xc000, 40, 14, 1);
    reg(0, 0x14); reg(1, 0x74); reg(11, 3); reg(10, 0);
    u32 *list = arena, *other = arena+240; for (u16 i = 0; i < 480; i++) arena[i] = 0;
    light(hlist, list+1, name_hook);
    static u8 row[SHORE+40];
    SCENE(0, NAME_LEN) {
        const Sign *s = ROM(Sign, SIGNS)+t; const u16 *p = ROM(u16, SIGNSETS)+(u32)s->set*64; for (u16 i = 0; i < 64; i++) pal[i] = p[i];
        /* which line of the sign: 120 is an empty one */
        s32 a = ((s32)56 << 8)-(s32)s->cy*s->inv; s16 inv = s->inv; u8 *r = row; u32 *l = list;
        for (u16 y = 0; y < SHORE; y++) { s16 v = a >> 8; a += inv; if ((u16)v > 111) v = 120; *r++ = v; *l++ = (u32)(u16)((v-y) & 1023) << 16; }
        u16 q = t*3; 
        for (u16 y = SHORE; y < 224; y++) {
            u16 d = y-SHORE; s16 m = SHORE-1-d-(d >> 1)+(SIN(q+d*9) >> 5); q += 1; if (m < 0) m = 0; if (m >= SHORE) m = SHORE-1;
            *l++ = (u32)(((u16)row[m]-y) & 1023) << 16 | (((SHORE-1-d*2)-y) & 1023);
        }
        list[SHORE] |= 0x80000000UL;
        s16 *h = hs; u8 w = t*2; s16 far = -(t >> 4); s16 sway = s->sway, x = s->x;
        for (u16 y = 0; y < SHORE; y++) { *h++ = x+((s16)(SIN(w)*sway) >> 7); *h++ = far; w += 3; }
        u8 w2 = t*5; for (u16 y = SHORE; y < 224; y++) { s16 k = (s16)(SIN(w2)*(s16)((y-SHORE+12) >> 2)) >> 8; w2 += 23; *h++ = x+k+((s16)(SIN(w)*sway) >> 7); *h++ = far+k; }
        lines_ = list; DONE ready = 1; u16 b = beats; while (ready) ; if ((u16)(beats-b) > 1) late++;
        u32 *z = list; list = other; other = z; pictures++;
    }
}
