/* One scene for the Mega Drive. Plane B: sky, sun, islands, sea, each line with
   its own shift. Plane A: the wave, in front; every 16 dots go up and down on
   their own, and the lower the line the faster it runs. Figures: the giant
   between the two, the rider and the drops in front of all. */
#include "../build/data.h"
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef short s16; typedef long s32; typedef signed char s8;
#define DATA (*(volatile u16 *)0xc00000)
#define CTRL (*(volatile u16 *)0xc00004)
#define CTRL32 (*(volatile u32 *)0xc00004)
#define LINE (*(volatile u16 *)0xc00008 >> 8)
#define ROM(t, a) ((const t *)(a))
typedef struct { s16 rx, lift; u8 rframe, set; s16 gx, gy; u8 gframe, flip, splash, pad; s16 sx, none; } Story;
typedef struct { u32 half[2], mask; } Giant;
typedef struct { s16 x, y, vx, vy; s16 life; } Drop;
const u8 *volatile sky; volatile u16 beats;
extern const u8 *song(const u8 *);
static u16 sat[320], pal[64]; static s16 hs[448], vs[40]; static Drop drop[44]; static u16 seed, late; volatile u16 line[4];
static u16 rnd(void) { seed ^= seed << 7; seed ^= seed >> 9; seed ^= seed << 8; return seed; }
#define SIN(a) (ROM(s8, SINE)[(u8)(a)])
static void reg(u16 r, u16 v) { CTRL = 0x8000 | r << 8 | v; }
static void vram(u16 a) { CTRL32 = 0x40000000UL | (u32)(a & 0x3fff) << 16 | a >> 14; }
static void dma(const void *from, u16 to, u16 bytes, u32 kind) {
    u32 s = (u32)from >> 1; u16 n = bytes >> 1; static volatile u32 go;
    reg(19, n & 255); reg(20, n >> 8); reg(21, s & 255); reg(22, s >> 8 & 255); reg(23, s >> 16 & 127);
    go = kind | (u32)(to & 0x3fff) << 16 | to >> 14; CTRL = go >> 16; CTRL = go;      /* the last word from RAM, as the chip wants */
}
#define TO_VRAM 0x40000080UL
#define TO_CRAM 0xc0000080UL
#define TO_VSRAM 0x40000090UL
static void copy(const void *from, u16 to, u16 words) { const u16 *s = from; vram(to); while (words--) DATA = *s++; }
static void throw(s16 x, s16 y, s16 vx, s16 vy, s16 life) {
    static u16 k; Drop *d = &drop[k]; if (++k == 44) k = 0; d->x = x << 4; d->y = y << 4; d->vx = vx; d->vy = vy; d->life = life;
}
int main(void) {
    static const u8 rest[20] = {0, 3, 6, 10, 13, 15, 16, 16, 16, 16, 16, 16, 16, 16, 15, 13, 10, 6, 3, 0};
    static const u8 regs[19] = {0x14, 0x34, 0x30, 0, 0x07, 0x6c, 0, 0, 0, 0, 0, 7, 0x81, 0x37, 0, 2, 0x01, 0, 0};
    /* planes at 0xc000 and 0xe000, figures 0xd800, line shifts 0xdc00 */
    for (u16 i = 0; i < 19; i++) reg(i, regs[i]);
    vram(0); for (u16 i = 0; i < 0x8000; i++) DATA = 0;
    CTRL32 = 0xc0000000UL; for (u16 i = 0; i < 64; i++) DATA = 0;
    copy(ROM(u8, TILES), 32, TILES_LEN/2); copy(ROM(u8, SKYMAP), 0xe000+20*128, 64*12); copy(ROM(u8, SKYMAP)+12*128, 0xe000, 64*16); copy(ROM(u8, DROPS), 0xd000, 256);
    vram(0xc000); for (u16 y = 0; y < 18; y++) for (u16 x = 0; x < 64; x++) DATA = ROM(u16, WAVEMAP)[y*32+(x & 31)];
    for (;;) {
        const Story *st = ROM(Story, STORY); const u8 *tune = ROM(u8, SONG); u32 run = 0; s16 ry = 100, lean = 0; u16 shown = 255, loading = 255, wanted = 255, part = 0, buf = 0, gbuf = 0, rshown = 255, rbuf = 0, last;
        seed = 1; for (u16 i = 0; i < 44; i++) drop[i].life = 0;         /* nothing copies .data: RAM starts at zero */
        sky = ROM(u8, SETS)+2; beats = 0; last = 0; CTRL32 = 0xc0000000UL; __asm__ volatile("move.w #0x2300,%sr");
        for (u16 t = 0; t < FRAMES; t++, st++) {
            const u8 *set = ROM(u8, SETS+(u32)st->set*SETSIZE); const u8 *crest = ROM(u8, CREST);
            /* ---- colours: some of them turn */
            const u16 *p = (const u16 *)(set+SETPAL); for (u16 i = 0; i < 64; i++) pal[i] = p[i];
            u16 a = (t >> 2) & 3, b = (t/3) % 5; for (u16 i = 0; i < 4; i++) pal[12+i] = p[12+((i+a) & 3)];
            for (u16 i = 0; i < 5; i++) pal[16+6+i] = p[16+6+(i+b) % 5];
            line[3] = LINE;
            /* ---- the wave */
            run += 72; s16 at = run >> 4; s16 swell = SIN(t) >> 4;
            /* the strip at the left edge takes column 19 of both planes, one AND the other: so
               the wave rests at 160 at both edges, and the sky stands at 160 everywhere */
            for (u16 k = 0; k < 20; k++) { s16 v = swell+(SIN((k*205 >> 4)+t*3) >> 5)+(SIN((k*205 >> 3)-t*5) >> 6); vs[k*2] = 160+(v*rest[k] >> 4); vs[k*2+1] = 160; }
            u32 *h = (u32 *)hs, near = run, more = run/52, fore = (u32)-(s32)at << 16;
#define ROWS(N, B) { u32 v = fore | (u16)(B); for (u16 y = 0; y < (N)/4; y++) { *h++ = v; *h++ = v; *h++ = v; *h++ = v; } for (u16 y = 0; y < (N)%4; y++) *h++ = v; }
            ROWS(20, -72-(t >> 1 & 255)) ROWS(16, -72-(t >> 2 & 255)) ROWS(77, -72)
            u8 p0 = -(t << 2), p1 = t*7;
            for (s16 y = 5; y < 57; y += 2) { u32 v = fore | (u16)(-72+(SIN(p0) >> 6)+(s16)((s16)(SIN(p1)*y) >> 11)); *h++ = v; *h++ = v; p0 += 16; p1 += 26; }
            h--;
            for (u16 y = 0; y < 60; y++) { near += more; *h++ = (u32)-(s32)(near >> 4) << 16; }
            line[2] = LINE;
            /* ---- the rider stays on it */
            s16 x = st->rx; u16 c = x+32 < 0 ? 0 : x+32 > 319 ? 319 : x+32; s16 up = crest[(c+at) & 255]+256-vs[(c >> 4)*2]; s16 slope = crest[(c+at+14) & 255]-crest[(c+at-14) & 255];
            ry += (((up-46) << 3)-ry) >> 1; lean += (slope*6-lean) >> 2; s16 y = (ry >> 3)-st->lift;
            u16 rf = st->rframe; if (rf == 255) { s16 l = 4-lean/32; rf = l < 0 ? 0 : l > 8 ? 8 : l; }
            /* ---- drops */
            if (st->lift < 4 && x > -40) { throw(x+2+(rnd() & 15), y+48, -8-(s16)(rnd() & 63), -(s16)(rnd() & 63), 6+(rnd() & 15)); }
            if (st->splash) { u16 n = st->splash == 1 ? 30 : 12, high = st->splash == 1 ? 74 : 40; s16 sx = st->sx < 24 ? 24 : st->sx > 296 ? 296 : st->sx, sy = crest[(sx+at) & 255]+256-vs[(sx >> 4)*2]; while (n--) { u16 v = rnd(); throw(sx-24+((v & 63)*48 >> 6), sy+4, (s16)(v >> 4 & 63)-32, -20-(s16)((v >> 8)*high >> 8), 24+(v >> 7 & 31)); } }
            if (st->gframe != 255 && st->gy < 120 && st->gy > -8) {                       /* it cuts the wave */
                u16 v = rnd(); s16 gx = st->gx+20+(v & 63)+(v >> 6 & 31);
                if (gx > 0 && gx < 320) { s16 sy = crest[(gx+at) & 255]+256-vs[(gx >> 4)*2]; if (sy < st->gy+134) throw(gx, sy+2, (s16)(v >> 4 & 63)-32, -14-(s16)(v >> 10 & 31), 18+(v >> 8 & 15)); }
            }
            /* ---- the figures' table: who comes first is in front */
            u16 *s = sat, n = 0;
#define PUT(X, Y, SIZE, TILE) { s16 X_ = (X)+128, Y_ = (Y)+128; if (X_ > 90 && X_ < 448 && Y_ > 90 && Y_ < 352 && n < 80) { *s++ = Y_; *s++ = (SIZE) << 8 | ++n; *s++ = (TILE); *s++ = X_; } }
            s16 rnew = rf != rshown;
            u16 tr = 0xc000 | (1920+(rnew ? rbuf ^ 1 : rbuf)*64);
            for (u16 k = 0; k < 4; k++) PUT(x+(k & 1)*32, y+(k >> 1)*32, 15, tr+k*16)
            wanted = st->gframe;
            if (wanted == 255) shown = 255;
            else if (shown != 255) {
                u32 m = ROM(Giant, GIANTS)[shown].mask; u16 tile = 888+gbuf*324; s16 yy = st->gy;
                for (u16 r = 0; r < 5; r++, yy += 32) for (u16 q = 0; q < 5; q++, m >>= 1) {
                    u16 w = q < 4 ? 4 : 2, hh = r < 4 ? 4 : 2; s16 xx = st->flip ? st->gx+144-q*32-w*8 : st->gx+q*32;
                    if (m & 1) PUT(xx, yy, (w-1) << 2 | (hh-1), 0x6000 | (st->flip ? 0x800 : 0) | tile)
                    tile += w*hh;
                }
            }
            /* the drops last: a line holds 320 points of figures, and it is they who go missing */
            Drop *d = drop;
            for (u16 i = 0; i < 44; i++, d++) if (d->life > 0) {
                d->life--; d->x += d->vx; d->y += d->vy; d->vy += 3; u16 k = d->life > 34 ? 0 : d->life > 20 ? 1 : d->life > 9 ? 2 : 3;
                PUT((d->x >> 4)-8, (d->y >> 4)-8, 5, 0xa000 | (1664+k*4))
            }
            line[1] = LINE;
            if (n) s[-3] &= 0xff00; else { sat[0] = 0; sat[1] = 0; }
            /* ---- the picture is over: everything at once */
            sky = set+2; if (beats != last) late++;
            last = beats; while (beats == last) ;
            last = beats;
            dma(sat, 0xd800, 640, TO_VRAM); dma(hs, 0xdc00, 896, TO_VRAM); dma(vs, 0, 80, TO_VSRAM); dma(pal, 0, 128, TO_CRAM);
            if (rnew) { rbuf ^= 1; rshown = rf; dma((void *)ROM(u32, RIDERS)[rf], 0xf000+rbuf*2048, 2048, TO_VRAM); }
            else {
                if (loading == 255 && wanted != 255 && wanted != shown) { loading = wanted; part = 0; buf = gbuf ^ 1; }
                if (loading != 255) { dma((void *)ROM(Giant, GIANTS)[loading].half[part], (888+buf*324)*32+part*5184, 5184, TO_VRAM); if (++part == 2) { shown = loading; gbuf = buf; loading = 255; } }
            }
            CTRL32 = 0xc0000000UL; line[0] = LINE; tune = song(tune);
            if (t == 0) reg(1, 0x74);
        }
    }
}
