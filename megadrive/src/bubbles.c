/* Sixty-four bubbles in space, 60 pictures a second. The shafts of light are the
   console's shadow turned inside out: everything is in shadow but where an empty
   plane, slanted line by line, says otherwise. */
typedef struct { u16 set; u8 a, b, c, one, two, mix; s16 size, x, y; } Cloud;
static void bubbles_hook(void) { if (ready) { dma(sat, 0xd800, 640, TO_VRAM); dma(hs, 0xdc00, 896, TO_VRAM); dma(pal, 0, 128, TO_CRAM); ready = 0; } }
static void bubbles(void) {
    dark(); PICTURE(KELP); load(BALLS, 0xd000, 512); map(KELP_M, 0xe000, 32, 28, 2);
    /* the shafts: nothing drawn, but in front */
    for (u16 r = 0; r < 32; r++) { at(0xc000+r*128); for (u16 c = 0; c < 64; c++) DATA = 0x11c71e03UL >> (c & 31) & 1 ? 0x8000 : 0; }
    reg(1, 0x74); reg(11, 3); reg(12, 0x89); light(stop, 0, bubbles_hook);
    u16 was = 0, mixing = 0;
    SCENE(0, BUBBLES_LEN) {
        const Cloud *s = ROM(Cloud, CLOUDS)+t; const u16 *p = ROM(u16, KELPSETS)+(u32)s->set*64; for (u16 i = 0; i < 64; i++) pal[i] = p[i];
        if (t-was > 1) late++;
        was = t;
        const s8 *A = ROM(s8, SHAPES)+s->one*192, *B = ROM(s8, SHAPES)+s->two*192; s16 mix = s->mix;
        static s8 mid[192]; const s8 *P = A; if (mix) {      /* half of them move at every picture: all at once is too much */
            u16 half = t & 1 ? 96 : 0; if (!mixing) { for (u16 i = 0; i < 192; i++) mid[i] = A[i]; mixing = 1; }
            const s8 *a = A+half, *b = B+half; s8 *m = mid+half; for (u16 i = 0; i < 96; i++, a++) *m++ = *a+((s16)MUL(*b++-*a, mix) >> 6); P = mid;
        } else mixing = 0;
        matrix(s->a, s->b, s->c); turn(P, mat, spun, 64);
        s16 near[32]; for (u16 i = 0; i < 32; i++) near[i] = MUL(ROM(s16, NEAR)[i*8+4], s->size) >> 8;
        /* the nearest in front: a list for each of 32 depths */
        static u8 first[32], next[64]; static struct { s16 x, y; u16 tile; } b[64]; for (u16 i = 0; i < 32; i++) first[i] = 255;
        const s16 *o = spun; s16 cx = s->x+120, cy = s->y+120; const u16 *look = ROM(u16, LOOKS);
        for (u16 i = 0; i < 64; i++) {
            s16 X = *o++, Y = *o++; u16 k = (u16)(*o++ + 128) >> 3; s16 q = near[k];
            b[i].x = (s16)(MUL(X, q) >> 8)+cx; b[i].y = cy-(s16)(MUL(Y, q) >> 8); b[i].tile = look[i]+ROM(u16, SIZES)[k]; next[i] = first[k]; first[k] = i;
        }
        fig = sat; figs = 0;
        for (s16 k = 31; k >= 0; k--) for (u16 i = first[k]; i != 255; i = next[i]) { *fig++ = b[i].y; *fig++ = 5 << 8 | ++figs; *fig++ = b[i].tile; *fig++ = b[i].x; }
        ENDFIGURES
        /* the shafts lean and drift, the picture behind sways */
        s16 *h = hs; s16 l = (SIN(t >> 1) >> 1) << 6, lean = 22+(SIN(t) >> 4); u8 w = t*2; s16 far = -(t >> 2);
        u16 g = l, m = lean, n = 56;
        if (mix) { n = 28; if (t & 1) { h += 224; g -= m*112; w += 224; } }        /* and half the shafts */
        while (n--) { s16 b = far+(SIN(w) >> 5); w += 8; *h++ = (s16)g >> 6; g -= m; *h++ = b; *h++ = (s16)g >> 6; g -= m; *h++ = b; *h++ = (s16)g >> 6; g -= m; *h++ = b; *h++ = (s16)g >> 6; g -= m; *h++ = b; }
        DONE ready = 1; while (ready) ; DONE pictures++;
    }
}
