/* The fish and its prey as solids, worked out while they are shown: corners turned,
   faces lit, sorted and filled into 192x160 dots of RAM, two pictures in turn. Behind
   them the sunken temple slides at 60 pictures a second. */
typedef struct { u16 set; u8 a, b, c, model; s16 size, x, y; } Pose;
typedef struct { u16 corners, faces; } Model;
#define SW 192
#define SH 160
static volatile u16 so_page, so_part; static u8 *volatile so_up; static s16 so_x[2], so_y[2]; static s16 left_[SH], right_[SH];
static u8 *canvas; static s16 px[160], py[160]; static u8 pz[160];
static const u8 *so_set; static s16 so_v;
static void solid_hook(void) {
    reg(10, 3); dma(hs, 0xdc00, 896, TO_VRAM); dma(so_set, 0, 128, TO_CRAM); sky = so_set+128;
    CTRL32 = 0x40000010UL; DATA = so_v; DATA = 0; reg(2, so_page ? 0x28 : 0x30);
    if (so_up) {
        dma(so_up+so_part*5120, 32+(so_page ^ 1)*SW*SH/2+so_part*5120, 5120, TO_VRAM);
        if (++so_part == 3) { so_part = 0; so_page ^= 1; so_up = 0; }      /* shown from the next picture on */
    }
}
static void solid_later(void) {
    u16 t = beats-from; if (t >= SOLID_LEN) t = SOLID_LEN-1;
    so_set = ROM(u8, SOLIDSETS)+(u32)ROM(Pose, POSES)[t].set*SOLIDSET; so_v = -so_y[so_page] & 1023;
    /* the far columns, the near ones, the floor: faster as it comes near; before them the window */
    u32 x = (u32)so_x[so_page] << 16, *h = (u32 *)hs, v = x | (u16)-(t >> 1); for (u16 y = 0; y < 38; y++) { *h++ = v; *h++ = v; *h++ = v; *h++ = v; }
    u16 f = -(t << 3), k = -(t >> 1); u32 g = (u32)f << 12, d = ((u32)(s32)(s16)k) << 12; for (u16 y = 152; y < 224; y++) { *h++ = x | (u16)((s32)g >> 16); g += d; }
}
extern void fill(u32 ink, u32 n, u8 *row, const s16 *l, const s16 *r, const void *ends);
static inline void edge(s16 x0, s16 y0, s16 x1, s16 y1, s16 *side) {
    s16 n = y1-y0; s32 step = MUL(x1-x0, ROM(s16, RECIP)[n]) << 1; s16 *p = side+y0; s16 x = x0, whole = step >> 16; u16 part = 0x8000, more = step; n--;
    __asm__ volatile("1: move.w %0,(%1)+\n add.w %5,%2\n addx.w %4,%0\n dbra %3,1b" : "+d"(x), "+a"(p), "+d"(part), "+d"(n) : "d"(whole), "d"(more) : "cc", "memory");
}
static void face(const u8 *c, u16 n, u32 ink) {
    s16 top = SH, bottom = 0; u16 a = c[n-1]; s16 xa = px[a], ya = py[a];
    do {
        u16 b = *c++; s16 xb = px[b], yb = py[b]; if (yb < top) top = yb; if (yb > bottom) bottom = yb;
        if (ya < yb) edge(xa, ya, xb, yb, right_); else if (yb < ya) edge(xb, yb, xa, ya, left_);
        xa = xb; ya = yb;
    } while (--n);
    if (bottom > top) fill(ink, bottom-top, canvas+top*4, left_+top, right_+top, ROM(u8, ENDS));
}
static void draw(const Pose *s) {
    const Model *m = ROM(Model, ROM(u32, MODELS)[s->model]); const s8 *v = (const s8 *)(m+1); u16 n = m->corners;
    matrix(s->a, s->b, s->c); turn(v, mat, spun, n); v += n*3;
    s16 near[32]; for (u16 i = 0; i < 32; i++) near[i] = MUL(ROM(s16, NEAR)[i*8+4], s->size) >> 8;
    const s16 *o = spun; for (u16 i = 0; i < n; i++) {
        s16 X = *o++, Y = *o++, Z = *o++; u16 z = Z+128; s16 p = near[z >> 3]; X = MUL(X, p) >> 8; Y = MUL(Y, p) >> 8;
        X += SW/2; Y = SH/2-Y; px[i] = X < 0 ? 0 : X > SW ? SW : X; py[i] = Y < 0 ? 0 : Y > SH-1 ? SH-1 : Y; pz[i] = z;
    }
    /* the light, turned the other way, once for all the faces: from above, left, before */
    s16 lx = (-50*mat[0]+80*mat[3]+84*mat[6]) >> 7, ly = (-50*mat[1]+80*mat[4]+84*mat[7]) >> 7, lz = (-50*mat[2]+80*mat[5]+84*mat[8]) >> 7;
    static u8 first[64], next[200]; for (u16 i = 0; i < 64; i++) first[i] = 255;
    static const u8 *at_[200]; const u8 *f = (const u8 *)v; u16 count = 0;
    for (u16 i = m->faces; i; i--) {      /* a face: how many corners, colour, shades, both sides, its upright, corners */
        u16 a = f[7], b = f[8], c = f[9], k = f[0]; const u8 *me = f; f += 7+4;
        if (!me[3] && MUL(px[b]-px[a], py[c]-py[a])-MUL(py[b]-py[a], px[c]-px[a]) <= 0) continue;
        u16 z = ((k == 3 ? pz[a]+pz[b]+pz[c]+pz[c] : pz[a]+pz[b]+pz[c]+pz[f[-1]]) >> 4); z += me[2] >> 4; if (z > 63) z = 63;
        at_[count] = me; next[count] = first[z]; first[z] = count++;
    }
    for (u16 z = 0; z < 64; z++) for (u16 i = first[z]; i != 255; i = next[i]) {
        const u8 *me = at_[i]; const s8 *q = (const s8 *)me+4; s16 l = (s16)((s16)MUL(q[0], lx)+(s16)MUL(q[1], ly)+(s16)MUL(q[2], lz)) >> 7; if (me[3] && l < 0) l = -l;
        u16 shades = me[2] & 15; l = (l+40)*shades >> 7; if (l < 0) l = 0; if (l >= shades) l = shades-1; u32 ink = (me[1]+l)*0x11111111UL;
        /* both sides: whichever way it is seen, it is walked the same way round */
        if (me[3] && MUL(px[me[8]]-px[me[7]], py[me[9]]-py[me[7]])-MUL(py[me[8]]-py[me[7]], px[me[9]]-px[me[7]]) <= 0) { u8 r[4]; u16 k = me[0]; for (u16 j = 0; j < k; j++) r[j] = me[7+k-1-j]; face(r, k, ink); }
        else face(me+7, me[0], ink);
    }
}
static void solid(void) {
    dark(); load(TEMPLE_T, TEMPLE_AT, 319*32); map(TEMPLE_M, 0xe000, 64, 28, 1);
    load(TEMPLE_T+319*32, 1408*32, TEMPLE_N-319*32);
    for (u16 p = 0; p < 2; p++) for (u16 r = 0; r < SH/8; r++) { at((p ? 0xa000 : 0xc000)+r*128); for (u16 c = 0; c < SW/8; c++) DATA = 0x2000 | (1+p*480+c*(SH/8)+r); }
    so_page = so_part = 0; so_up = 0; so_x[0] = so_x[1] = 64; so_y[0] = so_y[1] = 32;
    DONE reg(0, 0x14); reg(1, 0x74); reg(11, 3); so_set = ROM(u8, SOLIDSETS); so_v = -32 & 1023; later = solid_later; light(hband, ROM(u8, SOLIDSETS)+128, solid_hook);
    u8 *mine = (u8 *)arena; u16 k = 0;
    SCENE(0, SOLID_LEN) {
        const Pose *s = ROM(Pose, POSES)+t; canvas = mine+(k ? SW*SH/2 : 0);
        wipe(canvas+SW*SH/2, SW*SH/320); draw(s);
        while (so_up) ;
        so_x[so_page ^ 1] = 64+s->x; so_y[so_page ^ 1] = 32+s->y; DONE so_up = canvas; k ^= 1; pictures++;
    }
    while (so_up) ;
}
