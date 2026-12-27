/* The wave. Plane B: sky, sun, islands, sea, each line with its own shift. Plane A:
   the wave, in front; every 16 dots go up and down on their own, and the lower the
   line the faster it runs. Figures: the giant between the two, the rider and the
   drops in front of all. At the end the same sea, with the words. */
typedef struct { s16 rx, lift; u8 rframe, set; s16 gx, gy; u8 gframe, flip, splash, pad; s16 sx, none; } Story;
typedef struct { s16 x, y, vx, vy; s16 life; } Drop;
typedef struct { s16 x, y; u16 tile, on, off; } Letter;
static Drop drop[44];
static const u16 *skynext; static const void *up1; static u16 up1to, up1n;
static void surf_hook(void) {
    reg(10, 0);
    if (ready) {
        dma(sat, 0xd800, 640, TO_VRAM); dma(hs, 0xdc00, 896, TO_VRAM); dma(vs, 0, 80, TO_VSRAM); dma(pal, 0, 128, TO_CRAM);
        if (up1) { dma(up1, up1to, up1n, TO_VRAM); up1 = 0; }
        sky = skynext; ready = 0;
    }
}
static void throw(s16 x, s16 y, s16 vx, s16 vy, s16 life) {
    static u16 k; Drop *d = &drop[k]; if (++k == 44) k = 0; d->x = x << 4; d->y = y << 4; d->vx = vx; d->vy = vy; d->life = life;
}
static void surf(u32 story, u16 LEN, u16 words) {
    static const u8 rest[20] = {0, 3, 6, 10, 13, 15, 16, 16, 16, 16, 16, 16, 16, 16, 15, 13, 10, 6, 3, 0};
    dark(); load(TILES, 32, TILES_LEN); load(DROPS, 0xd000, 512); if (words) load(GLYPHS, 1212*32, GLYPHS_LEN);
    map(SKYMAP, 0xe000+20*128, 64, 12, 1); map(SKYMAP+12*128, 0xe000, 64, 16, 1); map(WAVEMAP, 0xc000, 32, 18, 2);
    u32 run = 0; s16 ry = 100, lean = 0; u16 shown = 255, loading = 255, wanted = 255, part = 0, buf = 0, gbuf = 0, rshown = 255, rbuf = 0, was = 0;
    for (u16 i = 0; i < 44; i++) drop[i].life = 0;
    reg(0, 0x14); reg(11, 7); up1 = 0; light(hsky, ROM(u8, SETS)+2, surf_hook);
    SCENE(0, LEN) {
        const Story *st = ROM(Story, story)+t; const u8 *set = ROM(u8, SETS+(u32)st->set*SETSIZE); const u8 *crest = ROM(u8, CREST);
        u16 passed = t-was; was = t; if (passed > 1) late++;
        /* ---- colours: some of them turn */
        const u16 *p = (const u16 *)(set+SETPAL); for (u16 i = 0; i < 64; i++) pal[i] = p[i];
        u16 a = (t >> 2) & 3, b = (t/3) % 5; for (u16 i = 0; i < 4; i++) pal[12+i] = p[12+((i+a) & 3)];
        for (u16 i = 0; i < 5; i++) pal[16+6+i] = p[16+6+(i+b) % 5];
        /* ---- the wave */
        while (passed--) run += 72;
        s16 at = run >> 4; s16 swell = SIN(t) >> 4;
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
        /* ---- the rider stays on it */
#define TOP(X) (crest[((X)+at) & 255]+256-vs[((X) >> 4)*2])
        s16 x = st->rx; u16 c = x+32 < 0 ? 0 : x+32 > 319 ? 319 : x+32; s16 slope = crest[(c+at+14) & 255]-crest[(c+at-14) & 255];
        ry += (((TOP(c)-46) << 3)-ry) >> 1; lean += (slope*6-lean) >> 2; s16 y = (ry >> 3)-st->lift;
        u16 rf = st->rframe; if (rf == 255) { s16 l = 4-lean/32; rf = l < 0 ? 0 : l > 8 ? 8 : l; }
        /* ---- drops */
        if (st->lift < 4 && x > -40) throw(x+2+(rnd() & 15), y+48, -8-(s16)(rnd() & 63), -(s16)(rnd() & 63), 6+(rnd() & 15));
        if (st->splash) { u16 n = st->splash == 1 ? 30 : 12, high = st->splash == 1 ? 74 : 40; s16 sx = st->sx < 24 ? 24 : st->sx > 296 ? 296 : st->sx, sy = TOP(sx); while (n--) { u16 v = rnd(); throw(sx-24+((v & 63)*48 >> 6), sy+4, (s16)(v >> 4 & 63)-32, -20-(s16)((v >> 8)*high >> 8), 24+(v >> 7 & 31)); } }
        if (st->gframe != 255 && st->gy < 120 && st->gy > -8) {                       /* it cuts the wave */
            u16 v = rnd(); s16 gx = st->gx+20+(v & 63)+(v >> 6 & 31);
            if (gx > 0 && gx < 320) { s16 sy = TOP(gx); if (sy < st->gy+134) throw(gx, sy+2, (s16)(v >> 4 & 63)-32, -14-(s16)(v >> 10 & 31), 18+(v >> 8 & 15)); }
        }
        /* ---- the figures' table: who comes first is in front */
        FIGURES
        if (words) for (const Letter *l = ROM(Letter, LETTERS); l->tile; l++) if (t >= l->on && t < l->off) {
            u16 in = t-l->on, out = l->off-t; s16 yy = l->y+(SIN(t*3+l->x) >> 6); if (in < 24) yy -= (24-in)*(24-in) >> 3; if (out < 24) yy -= (24-out)*(24-out) >> 3; PUT(l->x, yy, 5, l->tile)
        }
        s16 rnew = rf != rshown;
        u16 tr = 0xc000 | (1920+(rnew ? rbuf ^ 1 : rbuf)*64);
        for (u16 k = 0; k < 4; k++) PUT(x+(k & 1)*32, y+(k >> 1)*32, 15, tr+k*16)
        wanted = st->gframe;
        if (wanted == 255) shown = 255;
        else if (shown != 255) giant(st->gx, st->gy, shown, st->flip, 0x6000 | (888+gbuf*324));
        /* the drops last: a line holds 320 points of figures, and it is they who go missing */
        Drop *d = drop;
        for (u16 i = 0; i < 44; i++, d++) if (d->life > 0) {
            d->life--; d->x += d->vx; d->y += d->vy; d->vy += 3; u16 k = d->life > 34 ? 0 : d->life > 20 ? 1 : d->life > 9 ? 2 : 3;
            PUT((d->x >> 4)-8, (d->y >> 4)-8, 5, 0xa000 | (1664+k*4))
        }
        ENDFIGURES
        /* ---- one rider or half a giant a picture is what the blank has room for */
        if (rnew) { rbuf ^= 1; rshown = rf; up1 = (void *)ROM(u32, RIDERS)[rf]; up1to = 0xf000+rbuf*2048; up1n = 2048; }
        else {
            if (loading == 255 && wanted != 255 && wanted != shown) { loading = wanted; part = 0; buf = words ? 0 : gbuf ^ 1; }
            if (loading != 255) { up1 = (void *)ROM(Giant, GIANTS)[loading].half[part]; up1to = (888+buf*324)*32+part*5184; up1n = 5184; if (++part == 2) { shown = loading; gbuf = buf; loading = 255; } }
        }
        skynext = (const u16 *)(set+2); DONE ready = 1; while (ready) ; DONE
        reg(1, 0x74); pictures++;
    }
}
static void wave(void) { surf(STORY, WAVE_LEN, 0); }
static void end(void) { surf(STORY2, END_LEN, 1); }
