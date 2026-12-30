/* The PlayStation 2's demo: sixty times a second a list for the DMA is written, which feeds VU1 and the GS by itself.
   Who moves is solids already cut in handfuls (gen/pack.py), that VU1 places and lights (gen/micro.py). The sea, the rain, the
   bubbles and the kraken's arms are reckoned here, corner by corner, each time. The pictures are sent again when they are needed:
   the GS has room for a few at a time, but takes one in less than a ten-thousandth of a second. */
#include <kernel.h>
#include <sifrpc.h>
#include <iopheap.h>
#include <loadfile.h>
#include <iopcontrol.h>
#include <sbv_patches.h>
#include <graph.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <fcntl.h>
#include <malloc.h>
#include <libcdvd.h>
#include <unistd.h>

typedef struct { u32 pictures, row_at, solids, solid_at, textures, texture_at, words, word_at, waves, wave_at, blocks; s32 soap, gloss; } Head;
typedef struct { u16 w, h; u32 colours, points; } Texture;
typedef struct { u32 kind; s32 texture, program; u32 at; float scale; u32 soft, bytes, corners; } Part;
typedef struct { float radius; u32 parts, part_at, pad; } Solid;
typedef struct { float x, y, z; u16 solid; u8 arg, flags; u32 color; s16 m[9], size, a, b; } Item;                 /* flags: 2, an arm: a and b say how it bends */
typedef struct { float high, kx, kz, speed, phase, sharp; } Wave;
/* what a picture asks of the water and of what flies about; a layer's picture is followed by 1000 if it is light */
typedef struct { float t, sea, foam, cover, first, waves, level, tile, over_, under, deep[3], sky[3], glint, sun[3], heat;         /* over_, under: the foam's picture and the water's */
    struct { float many, x, y, z, wide, tall, speed, grow, look, c[4]; } a;             /* rises round a place, turning */
    struct { float many, vx, vy, vz, box, high, w, h, look, c[4], sway; } b;            /* blows past the eye */
    float bloom, flash, spare; } Mood;
typedef struct { float eye[3], r[9], sun[3], lamp[4], fog[2], shade; u32 fogged, warm, cold, over; u16 items, word; float drift, wind; Mood mood; } Row;
enum { LIT = 1, BLEND = 2, ADD = 4, NOFOG = 32, MOVES = 128, CLAMP = 256, ALPHA = 512, GLASS = 4096, WET = 8192, HEAT = 16384 };
extern u8 song_irx[], libsd_irx[]; extern u32 song_irx_size, libsd_irx_size;
extern u32 micro_begin[], micro_end[], micro_posed[], micro_plain[], micro_baked[], micro_gleam[], micro_gleamp[], micro_glass[], micro_dots[], micro_lamp[];
/* what the outside may ask (shoot.py): picture `ask`-1, and with `shot` its points in a file */
volatile struct { u32 ask, now, busy, corners, bytes, shot, late, pictures, part[4], vu; } talk __attribute__((aligned(64)));

static u8 *blob;         /* build/scene.bin, all of it: solids, pictures, words */
#define H ((const Head *)blob)
#define AT(o) ((const void *)(blob+(o)))
#define WIDE 640
#define TALL 480
#define FOCAL 560.f
#define NEAR 12.f
#define FAR 40000.f
#define PAGES(k) ((k)*32)       /* the GS's memory: pages of 8 KB, 32 blocks each */
enum { SCREEN = 0, DEPTH = 300, SMALL = 450, COLOURS = 474, SHELF = 478, END = 512, SLOTS = 32 };
#define REG(a) (*(volatile u32 *)(a))
#define REG64(a) (*(volatile u64 *)(a))
#define CHCR REG(0x10009000)

/* ---- the list for the DMA */
#ifdef CLOCKS
static u32 clock_; static inline u32 now_(void) { u32 v; __asm__ __volatile__("mfc0 %0, $9" : "=r"(v)); return v; }
#define FROM_HERE clock_ = now_()
#define SPENT(k) talk.part[k] = (now_()-clock_)/295
#else
#define FROM_HERE
#define SPENT(k)
#endif
static u32 room[2][320*1024] __attribute__((aligned(64))); static u32 *p, *tag; static int corners_, vu_;      /* vu_: how many beats VU1 will need, by the length of its loops, for the emulator does not say */
#include "lines.h"
#define COUNT(program, n) (corners_ += (n), vu_ += (n)*LINES[program]+40)
static void open_(void) { tag = p; p += 4; }
static void shut(void) { while ((u32)p & 15) *p++ = 0; tag[0] = 1u << 28 | ((p-tag)/4-1); tag[1] = tag[2] = tag[3] = 0; if (p == tag+4) p = tag; }
static void visit(const void *at) { shut(); p[0] = 5u << 28; p[1] = (u32)at & 0x1fffffff; p[2] = p[3] = 0; p += 4; open_(); }
static void borrow(const void *at, int q) { shut(); p[0] = 3u << 28 | q; p[1] = (u32)at & 0x1fffffff; p[2] = p[3] = 0; p += 4; open_(); }
#define VIF(c, n, i) ((u32)(c) << 24 | ((n) & 255) << 16 | (i))
#define FLUSHE VIF(0x10, 0, 0)
#define FLUSH VIF(0x11, 0, 0)
/* registers of the GS, straight to it */
static u32 *gif;
static void regs(void) { while ((u32)p & 15) *p++ = 0; p[0] = p[1] = 0; p[2] = FLUSH; gif = p+3; p += 8; }
static inline void reg(int r, u64 v) { *(u64 *)p = v; p[2] = r; p[3] = 0; p += 4; }
static void sent(void) { int n = (p-gif)/4-1+0; gif[0] = VIF(0x50, 0, n+1); gif[1] = 0x8000 | n; gif[2] = 1u << 28; gif[3] = 0xe; gif[4] = 0; }
enum { PRIM = 0, RGBAQ = 1, ST = 2, UV = 3, XYZ2 = 5, TEX0 = 6, CLAMP_ = 8, TEX1 = 0x14, XYOFFSET = 0x18, PRMODECONT = 0x1a, TEXA = 0x3b, FOGCOL = 0x3d, TEXFLUSH = 0x3f, SCISSOR = 0x40, ALPHA_ = 0x42, DTHE = 0x45, COLCLAMP = 0x46, TEST = 0x47, PABE = 0x49, FBA = 0x4a, FRAME = 0x4c, ZBUF = 0x4e, BITBLT = 0x50, TRXPOS = 0x51, TRXREG = 0x52, TRXDIR = 0x53, FINISH = 0x61 };
#define L(v) ((u64)(v))
#define OVER 0x44       /* what is behind shows through */
#define PLUS 0x48       /* light on light */

/* ---- pictures: which are on the GS now */
static u32 last_look; static struct { int page, pages, slot; } held[256]; static int next_page = SHELF, next_slot;
static u64 tex0(int t, int rgba) { const Texture *T = (const Texture *)AT(H->texture_at)+t; int w = 31-__builtin_clz(T->w), h = 31-__builtin_clz(T->h), b = (T->w+127)/128*2; return L(PAGES(held[t].page)) | L(b) << 14 | L(0x13) << 20 | L(w) << 26 | L(h) << 30 | L(rgba) << 34 | L(PAGES(COLOURS)+held[t].slot*4) << 37 | L(1) << 61; }
static void load(u32 where, int width, int format, int w, int h, const void *data, int bytes) {
    regs(); reg(BITBLT, L(where) << 32 | L(width) << 48 | L(format) << 56); reg(TRXPOS, 0); reg(TRXREG, L(w) | L(h) << 32); reg(TRXDIR, 0); sent();
    p[0] = p[1] = p[2] = 0; p[3] = VIF(0x50, 0, 1); p[4] = 0x8000 | bytes/16; p[5] = 0x08000000; p[6] = p[7] = 0; p += 8;
    p[0] = p[1] = p[2] = 0; p[3] = VIF(0x50, 0, bytes/16); p += 4; borrow(data, bytes/16);
}
static void need(int t) {
    if (t < 0 || held[t].pages) return;
    const Texture *T = (const Texture *)AT(H->texture_at)+t; int n = ((T->w+127)/128)*((T->h+63)/64); if (next_page+n > END) next_page = SHELF;
    for (int i = 0; i < (int)H->textures; i++) if (held[i].pages && ((held[i].page < next_page+n && held[i].page+held[i].pages > next_page) || held[i].slot == next_slot)) held[i].pages = 0;
    held[t].page = next_page; held[t].pages = n; held[t].slot = next_slot; next_page += n; next_slot = (next_slot+1)%SLOTS;
    load(PAGES(COLOURS)+held[t].slot*4, 1, 0, 16, 16, AT(T->colours), 1024); load(PAGES(held[t].page), (T->w+127)/128*2, 0x13, T->w, T->h, AT(T->points), T->w*T->h);
    regs(); reg(TEXFLUSH, 0); sent();
}

/* ---- the camera, and what VU1 must know of a solid */
static const Row *R; static const Mood *M; static float E[3], V[9], now_t; static int frame_;
static const float one[9] = { 1, 0, 0, 0, 1, 0, 0, 0, 1 };
typedef struct { const float *m, *at; float size, k; u32 color; } How;
static void way(float *o, const float *m, const float *at, float size) {          /* four columns, from a solid to the GS's whole field */
    float a = -(FAR+NEAR)/(FAR-NEAR), b = 2*NEAR*FAR/(FAR-NEAR), d[3] = { at[0]-E[0], at[1]-E[1], at[2]-E[2] };
    for (int c = 0; c < 4; c++) {
        float q[3]; for (int r = 0; r < 3; r++) q[r] = c < 3 ? (V[r*3]*m[c]+V[r*3+1]*m[3+c]+V[r*3+2]*m[6+c])*size : V[r*3]*d[0]+V[r*3+1]*d[1]+V[r*3+2]*d[2];
        o[c*4] = q[0]*FOCAL/2048; o[c*4+1] = -q[1]*FOCAL/2048; o[c*4+2] = -q[2]*a+(c == 3 ? b : 0); o[c*4+3] = -q[2];
    }
}
#define F4(o, a, b, c, d) { (o)[0] = a; (o)[1] = b; (o)[2] = c; (o)[3] = d; }
static u32 prim(int kind, int fog, int blend, int textured, int corner) { return 0x4000 | (kind | 8 | textured << 4 | fog << 5 | blend << 6) << 15 | (u32)corner << 28; }
static const u32 *PROGRAM[8]; static float mirror = 1, rim_ = 1; static int wide_;           /* mirror: -1 for who is seen in a floor at height 0 */
static void constants(const How *h, int program, u32 prim_, int fogged, const float *uv, const float *sky) {
    while ((u32)p & 15) *p++ = 0; p[0] = 0; p[1] = FLUSHE; p[2] = VIF(1, 0, 0x0101); p[3] = VIF(0x6c, 22, 0); p += 4; float *o = (float *)p; const float *m = h->m;
    way(o, m, h->at, h->size); F4(o+16, 2048, 2048, 8388607, 0) F4(o+20, 2048, 2048, 8388607, 255)
    float s[3] = { R->sun[0], R->sun[1]*mirror, R->sun[2] }, lit = 1, e[3] = { E[0]-h->at[0], E[1]*mirror-h->at[1], E[2]-h->at[2] }, L_[3] = { R->lamp[0]-h->at[0], R->lamp[1]*mirror-h->at[1], R->lamp[2]-h->at[2] };
    if (R->lamp[3] > 0 && program < 2) { float d = sqrtf(L_[0]*L_[0]+L_[1]*L_[1]+L_[2]*L_[2])+1; for (int i = 0; i < 3; i++) s[i] = L_[i]/d; lit = R->lamp[3]/(d+R->lamp[3]*.35f); if (lit > 1.5f) lit = 1.5f; }         /* a lantern: from where it is, less when it is far */
    float l = 1/(sqrtf(e[0]*e[0]+e[1]*e[1]+e[2]*e[2])+.01f), n = 1/127.f;
    for (int c = 0; c < 3; c++) { F4(o+24+c*4, (m[c]*s[0]+m[3+c]*s[1]+m[6+c]*s[2])*.8f*n, m[3+c]*mirror*.38f*n, -(m[c]*e[0]+m[3+c]*e[1]+m[6+c]*e[2])*l*n, 0) F4(o+64+c*4, (V[0]*m[c]+V[1]*m[3+c]+V[2]*m[6+c])*n, (V[3]*m[c]+V[4]*m[3+c]+V[5]*m[6+c])*n, (V[6]*m[c]+V[7]*m[3+c]+V[8]*m[6+c])*n, 0) }
    F4(o+36, .2f, .62f, wide_ ? 0 : .85f, 0) if (wide_) o[26] = o[30] = o[34] = 0;          /* land is in pieces: what changes with where each one is would show their edges */
    u32 t = h->color, w = R->warm, c = R->cold; float tr = (t >> 16 & 255)/255.f, tg = (t >> 8 & 255)/255.f, tb = (t & 255)/255.f, al = (t >> 24)*128/255.f, g = 128/255.f;
    float wr = (w >> 16 & 255)*g, wg = (w >> 8 & 255)*g, wb = (w & 255)*g, cr = (c >> 16 & 255)*g, cg = (c >> 8 & 255)*g, cb = (c & 255)*g;
    wr *= lit; wg *= lit; wb *= lit;
    if (program == 2) { F4(o+52, tr, tg, tb, al/128) }
    else if (program == 7) {        /* lit from a point, corner by corner */
        float k = 1/h->size, q = R->lamp[3]*n*k; F4(o+28, 0, 0, 0, 0) for (int c = 0; c < 3; c++) { o[24+c] = (m[c]*L_[0]+m[3+c]*L_[1]+m[6+c]*L_[2])*k; o[28+c] = m[3+c]*mirror*n; }
        F4(o+40, wr*tr*q, wg*tg*q, wb*tb*q, 0) F4(o+44, cr*tr*.4f, cg*tg*.4f, cb*tb*.4f, 0) F4(o+52, cr*tr*.6f, cg*tg*.6f, cb*tb*.6f, al)
    }
    else if (program >= 3) { F4(o+40, tr*sky[2], tg*sky[2], tb*sky[2], al*rim_) F4(o+44, 0, 0, 0, 0) F4(o+48, 0, 0, 0, 0) F4(o+52, tr*sky[3], tg*sky[3], tb*sky[3], sky[4]) }
    else { F4(o+40, wr*tr*1.25f, wg*tg*1.25f, wb*tb*1.25f, 0) F4(o+44, cr*tr, cg*tg, cb*tb, 0) F4(o+48, (cr+wr*.4f)*.75f, (cg+wg*.4f)*.75f, (cb+wb*.4f)*.75f, 0) F4(o+52, 0, 0, 0, al) }
    F4(o+56, 1-h->k, h->k, 0, 0) p[60] = 0; p[61] = prim_; p[62] = 0x412; p[63] = 0;
    float d = R->fog[1]-R->fog[0]; F4(o+76, fogged ? -255/d : 0, fogged ? 255*R->fog[1]/d : 255, 255, 0) F4(o+80, uv[0], uv[1], uv[2], program == 5 ? uv[3] : 0) if (sky) F4(o+84, sky[0], sky[1], 0, 0) else F4(o+84, 0, 0, 0, 0)
    p += 88; p[0] = VIF(0x14, 0, (PROGRAM[program]-micro_begin)/2); p[1] = FLUSHE; p[2] = p[3] = 0; p += 4;
}
static void looks(int t, int rgba, u32 kind) {
    u32 me = (u32)(t+2) << 16 | rgba << 15 | (kind & (CLAMP | ADD | BLEND)); if (me == last_look) return;
    need(t); last_look = me; regs(); if (t >= 0) { reg(TEX0, tex0(t, rgba)); reg(TEX1, 0x60); reg(CLAMP_, kind & CLAMP ? 5 : 0); }
    reg(ALPHA_, kind & ADD ? PLUS : OVER); reg(TEST, kind & BLEND ? 0x5000d : 0x50000); reg(ZBUF, L(DEPTH) | L(1) << 24 | L(kind & BLEND ? 1 : 0) << 32); sent();
}

/* ---- the kraken's arms: each corner is put along a line that bends */
typedef struct { u32 place, look, many, pad; u16 i[]; } Handful;
typedef struct { u32 lots, corners, corner_at, pad; } Soft;
static u8 bend_room[2][8][40*1024] __attribute__((aligned(64))); static u32 bend_has[2][8]; static int arm;       /* each arm has its own copy of the solid, only its places are written again */
static const void *bent(const Part *q, const Item *it) {
    if (arm >= 8 || q->bytes > sizeof bend_room[0][0]) return AT(q->at);
    u8 *o = bend_room[frame_][arm]; if (bend_has[frame_][arm] != q->at) { memcpy(o, AT(q->at), q->bytes); bend_has[frame_][arm] = q->at; } arm++;
    float curl = it->a/1000.f, ph = it->b/1000.f, much = it->arg/255.f, x = 0, y = 0, k = 1/q->scale; static float line[33][4]; static u32 done[1024][3]; const float LONG = 330/32.f;
    for (int i = 0; i <= 32; i++) { float u = i/32.f, a = -.35f*curl+curl*2.7f*u*u+much*(1.1f*u*sinf(ph-u*4.2f)+.5f*u*u*sinf(ph*1.7f-u*7)); line[i][0] = x*k; line[i][1] = y*k; line[i][2] = sinf(a); line[i][3] = cosf(a); x += line[i][2]*LONG; y += line[i][3]*LONG; }
    const Soft *s = AT(q->soft); const float *c = AT(s->corner_at); int n = s->corners;           /* how far along, across, up, and how it looks in the same three ways */
    for (int i = 0; i < n; i++, c += 6) {
        float u = c[0]*31.99f; int j = u; u -= j; const float *a = line[j], *b = line[j+1]; float sn = a[2]+(b[2]-a[2])*u, cs = a[3]+(b[3]-a[3])*u, w = c[1]*k;
        int px = a[0]+(b[0]-a[0])*u+cs*w, py = a[1]+(b[1]-a[1])*u-sn*w, nx = (cs*c[3]+sn*c[4])*120, ny = (cs*c[4]-sn*c[3])*120; done[i][0] = (px & 0xffff) | py << 16; done[i][1] = (int)(c[2]*k) & 0xffff; done[i][2] = (nx & 255) | (ny & 255) << 8 | ((int)(c[5]*120) & 255) << 16;
    }
    const u8 *l = (const u8 *)(s+1);
    for (int m = s->lots; m--;) {
        const Handful *h = (const Handful *)l; u32 *v = (u32 *)(o+(h->place-q->at)), *w = (u32 *)(o+(h->look-q->at));
        for (int i = 0; i < (int)h->many; i++, v += 2) { const u32 *d = done[h->i[i]]; v[0] = d[0]; ((u16 *)v)[2] = d[1]; w[i] = d[2]; }
        l += 16+((h->many*2+15) & ~15);
    }
    return o;
}

static void bends(const Item *it, const Solid *s, float *g0, int heat) {        /* the picture of what is behind, and how far the glass moves it */
    float deep = -(V[6]*(it->x-E[0])+V[7]*(it->y-E[1])+V[8]*(it->z-E[2])), big = heat ? 14*it->arg/255.f : FOCAL*it->size/256.f*s->radius/(deep < 60 ? 60 : deep)*.30f; if (big > 90) big = 90; F4(g0, 1/1024.f, 1/512.f, -big/1024, big/512)
    regs(); reg(TEX0, L(PAGES(SMALL)) | L(5) << 14 | L(2) << 20 | L(9) << 26 | L(8) << 30); reg(TEX1, 0x60); reg(CLAMP_, L(2) | L(2) << 2 | L(318) << 14 | L(238) << 34); reg(ALPHA_, OVER); reg(TEST, heat ? 0x5000d : 0x50000); reg(ZBUF, L(DEPTH) | L(1) << 24 | L(1) << 32); sent(); last_look = 0;
}
static void solid(const Item *it) {
    mirror = it->flags & 8 ? -1 : 1;
    const Solid *s = (const Solid *)AT(H->solid_at)+it->solid; float m[9]; for (int i = 0; i < 9; i++) m[i] = it->m[i]/8192.f;
    How h = { m, &it->x, it->size/256.f, it->arg/255.f, it->color }; const Part *q = AT(s->part_at); float away = -(V[6]*(it->x-E[0])+V[7]*(it->y-E[1])+V[8]*(it->z-E[2])); wide_ = s->radius*h.size > 450; int near_ = !(it->flags & 8) && s->radius*h.size*FOCAL > away*24;           /* the gloss, only on what is not too small to show it */
    for (int i = 0; i < (int)s->parts; i++, q++) {
        How g = h; g.size *= q->scale; int kind = q->kind | ((it->color >> 24) < 255 ? BLEND : 0), fog = !(kind & NOFOG), t = q->texture; float uv[3] = { 0, 0, 1 }; if (kind & MOVES) { uv[0] = R->drift*.37f; uv[1] = R->drift; uv[0] -= (int)uv[0]; uv[1] -= (int)uv[1]; }
        if (kind & GLASS) {         /* what is behind it, bent, then a skin of soap */
            float a[5] = { -(2048-WIDE/2)/1024.f, -(2048-TALL/2)/512.f, 40, 122, 128 }, g0[4];
            if (kind & HEAT) { a[2] = 0; a[3] = 128; a[4] = 0; rim_ = 7.4f; bends(it, s, g0, 1); constants(&g, 5, prim(4, 0, 1, 1, 3), 0, g0, a); rim_ = 1; visit(AT(q->at)); COUNT(5, q->corners); continue; }
            if (it->arg && !(it->flags & 8)) { bends(it, s, g0, 0); constants(&g, 5, prim(4, 0, 0, 1, 3), 0, g0, a); visit(AT(q->at)); COUNT(5, q->corners); }
            float b[5] = { .5f, .5f, 190, 34, 20 }; looks(H->soap, 1, BLEND | CLAMP); b[2] = 150; g.color = (it->color & 0xffffff) | (it->color >> 24) << 24; constants(&g, 3, prim(4, 0, 1, 1, 3), 0, uv, b); visit(AT(q->at)); COUNT(3, q->corners); continue;
        }
        const void *at = it->flags & 2 && q->soft ? bent(q, it) : AT(q->at); int blend = !!(kind & BLEND), how = q->program == 1 && R->lamp[3] > 0 && !(kind & WET) ? 7 : q->program;
        looks(t, !!(kind & ALPHA), kind); constants(&g, how, prim(4, fog, blend, t >= 0, 3), fog, uv, 0); visit(at); COUNT(how, q->corners);
        if (kind & WET && !blend && near_) { float b[5] = { .5f, .5f, 105*M->glint, 34*M->glint, 128 }; looks(H->gloss, 1, BLEND | ADD | CLAMP); constants(&g, q->program ? 3 : 4, prim(4, 0, 1, 1, 3), 0, uv, b); visit(at); COUNT(q->program ? 3 : 4, q->corners); }
    }
}

/* ---- the sea: rows of corners before the eye, denser near it; each wave turns its corners in a circle, so that crests are sharp */
#define ROWS 44
#define COLS 65
typedef struct { s16 x, y, z, foam; u8 c[4], g[4]; } Drop;
static Drop sea_[ROWS][COLS+3]; static float sea_wide[ROWS];
static inline int byte_(float v) { return (int)fminf(fmaxf(v, 0), 255); }
#define SEA .55f      /* the world's length in a corner's whole numbers */
typedef float Four[4] __attribute__((aligned(16)));
static struct { Four c, s, k, l; } swell[8] __attribute__((aligned(64)));         /* each wave: cosine and sine for four corners, what it does to them, how it turns */
static Four sum[6] __attribute__((aligned(64)));
/* four corners at a time on VU0: every wave adds its height, its two shifts, its two slopes and how it gathers the water, then turns on */
static inline void waves4(int n) {
    void *w = swell; __asm__ __volatile__(
        "vsub.xyzw $vf10,$vf0,$vf0\n vsub.xyzw $vf11,$vf0,$vf0\n vsub.xyzw $vf12,$vf0,$vf0\n vsub.xyzw $vf13,$vf0,$vf0\n vsub.xyzw $vf14,$vf0,$vf0\n vsub.xyzw $vf15,$vf0,$vf0\n"
        "1: lqc2 $vf1,0(%0)\n lqc2 $vf2,16(%0)\n lqc2 $vf3,32(%0)\n lqc2 $vf4,48(%0)\n addiu %1,%1,-1\n"
        "vadd.xyzw $vf10,$vf10,$vf1\n"
        "vaddax.xyzw $ACC,$vf11,$vf0x\n vmsubx.xyzw $vf11,$vf2,$vf3x\n"
        "vaddax.xyzw $ACC,$vf12,$vf0x\n vmsuby.xyzw $vf12,$vf2,$vf3y\n"
        "vaddax.xyzw $ACC,$vf13,$vf0x\n vmaddz.xyzw $vf13,$vf2,$vf3z\n"
        "vaddax.xyzw $ACC,$vf14,$vf0x\n vmaddw.xyzw $vf14,$vf2,$vf3w\n"
        "vaddax.xyzw $ACC,$vf15,$vf0x\n vmaddx.xyzw $vf15,$vf1,$vf4x\n"
        "vmulay.xyzw $ACC,$vf1,$vf4y\n vmsubz.xyzw $vf5,$vf2,$vf4z\n"
        "vmulay.xyzw $ACC,$vf2,$vf4y\n vmaddz.xyzw $vf6,$vf1,$vf4z\n"
        "sqc2 $vf5,0(%0)\n sqc2 $vf6,16(%0)\n addiu %0,%0,64\n bnez %1,1b\n nop\n"
        "sqc2 $vf10,0(%2)\n sqc2 $vf11,16(%2)\n sqc2 $vf12,32(%2)\n sqc2 $vf13,48(%2)\n sqc2 $vf14,64(%2)\n sqc2 $vf15,80(%2)\n"
        : "+r"(w), "+r"(n) : "r"(sum) : "memory");
}
static void sea(void) {
    if (M->waves <= 0) return;
    float f[2] = { -V[6], -V[8] }, l = sqrtf(f[0]*f[0]+f[1]*f[1])+1e-5f; f[0] /= l; f[1] /= l; float r[2] = { -f[1], f[0] }, up_ = E[1]-M->level, down = asinf(V[7] > 1 ? 1 : V[7])+.50f, d = down < .05f ? 700 : (up_-240)/tanf(down > 1.5f ? 1.5f : down)-190, step = 28, t = now_t; const Wave *W = (const Wave *)AT(H->wave_at)+(int)M->first; int nw = M->waves;
    float sx = M->sun[0], sy = M->sun[1], sz = M->sun[2]; u32 wa = R->warm; float wr = (wa >> 16 & 255)*.5f, wg = (wa >> 8 & 255)*.5f, wb = (wa & 255)*.5f, D[3], S[3], small = 1/SEA, foam = M->foam*2.2f*128, cover = M->cover*128; for (int i = 0; i < 3; i++) { D[i] = M->deep[i]*.5f; S[i] = M->sky[i]*.5f; }
    float mr = 90*M->glint*(wr*2+40)/255, mg = 90*M->glint*(wg*2+40)/255, mb = 90*M->glint*(wb*2+60)/255;
    if (d < -420) d = -420; if (d > 500) d = 500;
    for (int i = 0; i < ROWS; i++, d += step, step *= 1.083f) {
        float wide = 520+(d+420)*.80f, gap = wide*2/(COLS-1), x0 = E[0]+f[0]*d-r[0]*wide, z0 = E[2]+f[1]*d-r[1]*wide, dx = r[0]*gap, dz = r[1]*gap; int n = 0; sea_wide[i] = wide;
        for (int k = 0; k < nw; k++) {
            const Wave *w = W+k; float kk = sqrtf(w->kx*w->kx+w->kz*w->kz), far = 1.6f-(gap > step ? gap : step)*kk*.75f; if (far <= 0) continue; if (far > 1) far = 1;
            float h = w->high*M->sea*far, th = w->kx*x0+w->kz*z0-w->speed*t+w->phase, dt = w->kx*dx+w->kz*dz, c = cosf(th)*h, s = sinf(th)*h, dc = cosf(dt), ds = sinf(dt), q = w->sharp/kk;
            for (int j = 0; j < 4; j++) { swell[n].c[j] = c; swell[n].s[j] = s; float m = c*dc-s*ds; s = s*dc+c*ds; c = m; }
            float c2 = dc*dc-ds*ds, s2 = 2*dc*ds; F4(swell[n].k, w->kx*q, w->kz*q, w->kx, w->kz) F4(swell[n].l, kk*w->sharp, c2*c2-s2*s2, 2*c2*s2, 0) n++;
        }
        float X0 = x0-E[0], Z0 = z0-E[2], Y0 = -up_; Drop *p = sea_[i];
        for (int q = 0; q < COLS; q += 4) {
            if (n) waves4(n); else memset(sum, 0, sizeof sum);
            for (int j = 0; j < 4; j++, p++, X0 += dx, Z0 += dz) {
                float h = sum[0][j], gx = sum[3][j], gz = sum[4][j], X = X0+sum[1][j], Y = Y0+h, Z = Z0+sum[2][j], n = 1/sqrtf(1+gx*gx+gz*gz), nx = gx*n, nz = gz*n, e = 1/sqrtf(X*X+Y*Y+Z*Z+1), vx = -X*e, vy = -Y*e, vz = -Z*e;
                p->x = X*small; p->y = Y*small; p->z = Z*small;
                float c = fmaxf(nx*vx+n*vy+nz*vz, 0), fr = 1-c; fr *= fr; fr = .06f+.94f*fr*fr;           /* what it mirrors, more of it towards the edge */
                float hy = 2*c*n-vy, g = fmaxf((2*c*nx-vx)*sx+hy*sy+(2*c*nz-vz)*sz, 0); g *= g; g *= g; g *= g; g *= g; g *= g;     /* the sun in it */
                float thin = fmaxf((h*.0042f+.25f)*(1-(vx*sx+vz*sz)*.6f), 0), sun = .55f+.4f*fmaxf(n*sy+nx*sx+nz*sz, 0), under = 1-fr, over = fr*(1.11f-.26f*fmaxf(hy, 0)), G = g*.5f*M->glint;
                p->c[0] = byte_(D[0]*(sun+thin*1.5f)*under+S[0]*over+wr*G); p->c[1] = byte_(D[1]*(sun+thin*2.2f)*under+S[1]*over+wg*G); p->c[2] = byte_(D[2]*(sun+thin*1.8f)*under+S[2]*over+wb*G); p->c[3] = 128;
                p->foam = (int)fminf(fmaxf((sum[5][j]*1.25f-.42f)*foam+cover, 0), 128); float gl = fr*.55f+g*2.2f; p->g[0] = byte_(gl*mr); p->g[1] = byte_(gl*mg); p->g[2] = byte_(gl*mb); p->g[3] = 128;
            }
        }
    }
    /* what covers it: three pictures, one over the other */
    const u32 white = M->cover > 0 ? (u32)byte_(M->sky[0]*.5f) | (u32)byte_(M->sky[1]*.5f) << 8 | (u32)byte_(M->sky[2]*.5f) << 16 : 0x00f4eee8u; const float zero[3] = { E[0], E[1], E[2] }, wider = M->tile; How h = { one, zero, SEA, 0, 0xffffffff };
    for (int pass = 0; pass < 3; pass++) {
        int kind = pass == 0 ? 0 : pass == 1 ? BLEND | ADD : BLEND, tx = pass == 2 ? M->over_ : M->under; float tile = (pass == 0 ? 620 : pass == 1 ? 290 : 540)*wider, dr = (pass == 1 ? -now_t*.045f : now_t*.02f)/wider; if (pass == 1 && M->glint <= 0) continue; if (pass == 2 && M->foam+M->cover <= 0) continue;
        looks(tx, pass == 2, kind); float had = 0; u32 mist = pass == 1 ? 0 : R->fogged; regs(); reg(FOGCOL, L(mist >> 16 & 255) | L(mist & 0xff00) | L(mist & 255) << 16); sent();       /* light on light fades into black */
        for (int i = 0; i+1 < ROWS; i++) {
            float big = 1; while (sea_wide[i+1]*1.5f/tile > big*7) big *= 2;
            if (big != had) { had = big; float ou = E[0]/tile+dr, ov = E[2]/tile+dr*.7f, uv[3] = { ou-floorf(ou), ov-floorf(ov), big }; constants(&h, 2, prim(4, 1, pass > 0, 1, 3), 1, uv, 0); }
            float k = 4096*SEA/tile/big;
            for (int half = 0; half < 2; half++) {
                Drop *a = sea_[i]+half*32, *b = sea_[i+1]+half*32; int n = 33;
                if (pass == 2) { int m = 0; for (int q = 0; q < n; q++) m |= a[q].foam | b[q].foam; if (!m) continue; }
                *p++ = VIF(1, 0, 0x0101); *p++ = VIF(0x6c, 1, 0x8000); *p++ = n*2; *p++ = 0; *p++ = 0; *p++ = 0; *p++ = VIF(1, 0, 0x0103); *p++ = VIF(0x6d, n*2, 0x8001); u32 *A = p, *B = A+n*4+1, *C = B+n*2+1;
                B[-1] = VIF(0x6e, n*2, 0xc002); C[-1] = VIF(0x65, n*2, 0x8003);
                for (int q = 0; q < n; q++) for (int w = 0; w < 2; w++) {
                    const Drop *o = w ? b+q : a+q; *A++ = (u16)o->x | (u32)(u16)o->y << 16; *A++ = (u16)o->z | (q ? 0 : 0x80000000u); *B++ = pass == 0 ? *(const u32 *)o->c : pass == 1 ? *(const u32 *)o->g : white | (u32)o->foam << 24; *C++ = (u16)(s16)(o->x*k) | (u32)(u16)(s16)(o->z*k) << 16;
                }
                p = C; *p++ = VIF(0x17, 0, 0); COUNT(2, n*2);
            }
        }
        shut(); open_();
    }
}

/* ---- rain, and bubbles by the thousand: where each one is follows from its number and the time */
static float chance[4096][4], sines[1280];
#define TURN 162.97466f       /* 1024 for a whole turn */
#define SINE(a) sines[(int)((a)*TURN) & 1023]
#define COSINE(a) sines[((int)((a)*TURN) & 1023)+256]
static inline __attribute__((always_inline)) void dots(int n, void (*where)(int, float *, u32 *), int t, u32 kind, float wide, float tall, u32 fog) {
    if (n <= 0) return; looks(t, 1, kind | BLEND); How h = { one, E, 1, 0, 0xffffffff }; float uv[3] = { wide*FOCAL, tall*FOCAL, 0 }; constants(&h, 6, prim(6, 0, 1, 1, 5), 0, uv, 0);
    { float *o = (float *)(p-4-88); for (int c = 0; c < 4; c++) { o[c*4] *= 1.15f; o[c*4+1] *= 1.15f; } o[16] = o[17] = 2048/1.15f;       /* left out a little before the field's edge, where half of one would come back from the other side */
      F4(o+68, 0, 0, 1, 0) F4(o+72, 1, 1, 1, 0) ((u32 *)o)[62] = 0x42412; }
    for (int i = 0; i < n; i += 70) {
        int m = n-i < 70 ? n-i : 70; *p++ = VIF(1, 0, 0x0101); *p++ = VIF(0x6c, m*2+1, 0x8000); *p++ = m; *p++ = 0; *p++ = 0; *p++ = 0;
        for (int j = 0; j < m; j++) { float o[4]; u32 c[4]; where(i+j, o, c); memcpy(p, o, 16); memcpy(p+4, c, 16); p += 8; }
        *p++ = VIF(0x17, 0, 0); COUNT(6, m);
    }
    shut(); open_();
}
static inline float part(float v) { return v-floorf(v); }
static inline void blown(int i, float *o, u32 *c) {
    const float *h = chance[i & 4095]; float w = M->b.box, y = M->b.high, s = M->b.sway*SINE(now_t*(1.2f+h[3])+h[2]*6.2832f+64), x = h[0]*w+now_t*M->b.vx+s, z = h[1]*w+now_t*M->b.vz+s*.6f, q = h[2]*y+now_t*M->b.vy*(1+h[3]*.25f);
    o[0] = (part((x-E[0])/w)-.5f)*w; o[1] = (part((q-E[1])/y)-.5f)*y; o[2] = (part((z-E[2])/w)-.5f)*w; float deep = -(V[6]*o[0]+V[7]*o[1]+V[8]*o[2]), k = .75f+.5f*h[1]; o[3] = deep < w*.16f ? 0 : k; k = .75f+.25f*h[3]; for (int j = 0; j < 3; j++) c[j] = M->b.c[j]*k; c[3] = M->b.c[3];
}
static inline void rising(int i, float *o, u32 *c) {
    const float *h = chance[i & 4095]; float g = h[0]+now_t*M->a.speed*(1+1.4f*h[1]); g -= (int)g; float a = h[2]*6.2832f+now_t*(.5f+.9f*h[3])+g*2.6f, r = M->a.wide*(.25f+.95f*h[1]*h[1]+.25f*SINE(g*9+h[3]*6)), s = 5+22*h[3]*h[3]*h[3]+9*h[0];
    o[0] = M->a.x+COSINE(a)*r-E[0]; o[1] = M->a.y+g*M->a.tall-E[1]; o[2] = M->a.z+SINE(a)*r-E[2]; float k = g < .1f ? g*10 : g > .9f ? (1-g)*10 : 1; o[3] = -(V[6]*o[0]+V[7]*o[1]+V[8]*o[2]) < 200 ? 0 : s*M->a.grow*k; float l = .9f+.1f*h[2]; for (int j = 0; j < 3; j++) c[j] = M->a.c[j]*l; c[3] = M->a.c[3];
}
#define LOOK(v) ((int)(v)%1000), (v) >= 1000 ? ADD | CLAMP : CLAMP
static void sky_of(void) { if (M->a.many >= 1) dots(M->a.many, rising, LOOK(M->a.look), 1, 1, 0); }
static void wind(void) { if (M->b.many >= 1) dots(M->b.many, blown, LOOK(M->b.look), M->b.w, M->b.h, 0); }

/* ---- the whole picture: what shines spills over; words; the dark at the ends */
static void flat(float x0, float y0, float x1, float y1, float u0, float v0, float u1, float v1, u32 c, int kind) {        /* in points of what is drawn on and of the picture */
    reg(PRIM, 6 | kind); reg(RGBAQ, L(c) | L(0x3f800000) << 32);
    for (int i = 0; i < 2; i++) { float x = i ? x1 : x0, y = i ? y1 : y0, u = i ? u1 : u0, v = i ? v1 : v0; reg(UV, L((int)(u*16)) | L((int)(v*16)) << 16); reg(XYZ2, L((int)((x+1024)*16)) | L((int)((y+1024)*16)) << 16 | L(0xffffff) << 32); }
}
static void onto(int page, int width, int w, int h, int dx, int dy) { reg(TEXFLUSH, 0); reg(FRAME, L(page) | L(width) << 16); reg(XYOFFSET, L((2048-dx)*16) | L((2048-dy)*16) << 32); reg(SCISSOR, L(w-1) << 16 | L(h-1) << 48); }
#define FROM(page, width, w, h) reg(TEX0, L(PAGES(page)) | L(width) << 14 | L(w) << 26 | L(h) << 30 | L(1) << 35)
static void finish(void) {
    last_look = 0; int me = SCREEN+(frame_ ? 150 : 0), a = SMALL, b = SMALL+12; const int T = 0x110, B = 0x150;      /* with a picture, by points; and mixed */
    regs(); reg(TEST, 0x30000); reg(ZBUF, L(DEPTH) | L(1) << 24 | L(1) << 32); reg(TEX1, 0x60); reg(CLAMP_, 5);
    if (M->bloom > 0) {
        onto(a, 3, 160, 120, 1024, 1024); FROM(me, 10, 10, 9); flat(0, 0, 160, 120, 1, 1, 641, 481, 0x80808080, T);
        reg(ALPHA_, L(0x80) << 32 | 2 | 0 << 2 | 2 << 4 | 1 << 6); flat(0, 0, 160, 120, 0, 0, 0, 0, 0x80606870, 0x40);          /* only what is bright stays */
        for (int k = 0; k < 2; k++) {
            float s = k ? 5 : 2; for (int d = 0; d < 2; d++) {
                int to = d ? a : b, by = d ? b : a; onto(to, 3, 160, 120, 1024, 1024); FROM(by, 3, 8, 7);
                for (int i = 0; i < 4; i++) { float q = (i-1.5f)*s; u32 al = i == 0 ? 128 : 128/(i+1); reg(ALPHA_, L(al) << 32 | 0 | 1 << 2 | 2 << 4 | 1 << 6); reg(CLAMP_, L(2) | L(2) << 2 | L(0) << 4 | L(159) << 14 | L(0) << 24 | L(119) << 34); flat(0, 0, 160, 120, .5f+(d ? 0 : q), .5f+(d ? q : 0), 160.5f+(d ? 0 : q), 120.5f+(d ? q : 0), 0x80808080, B); }
            }
        }
        onto(me, 10, WIDE, TALL, 1024, 1024); FROM(a, 3, 8, 7); reg(ALPHA_, L(byte_(M->bloom*128)) << 32 | 0 | 2 << 2 | 2 << 4 | 1 << 6); flat(0, 0, WIDE, TALL, 0, 0, 160, 120, 0x80808080, B);
    } else onto(me, 10, WIDE, TALL, 1024, 1024);
    if (M->flash > 0) { reg(ALPHA_, PLUS); flat(0, 0, WIDE, TALL, 0, 0, 0, 0, L(byte_(M->flash*70)) << 24 | 0xffe8d8, 0x40); }
    sent();
    if (R->word) { int t = ((const u32 *)AT(H->word_at))[R->word-1]; need(t); regs(); reg(TEST, 0x30000); reg(TEX0, tex0(t, 1)); reg(CLAMP_, 5); reg(ALPHA_, OVER); flat(64, 398, 576, 462, .5f, .5f, 512.5f, 64.5f, 0x80808080, B); sent(); }
    regs(); if (R->over >> 24) { u32 o = R->over; reg(ALPHA_, OVER); flat(0, 0, WIDE, TALL, 0, 0, 0, 0, ((o >> 24)*128/255+1) << 24 | (o & 255) << 16 | (o >> 8 & 255) << 8 | (o >> 16 & 255), 0x40); }
    reg(FINISH, 0); sent();
}
static void glance(void) {              /* a small copy of all that is behind the bubbles, for them to bend; it lies where the glow will be made later */
    last_look = 0; int me = SCREEN+(frame_ ? 150 : 0); regs(); reg(TEST, 0x30000); reg(ZBUF, L(DEPTH) | L(1) << 24 | L(1) << 32); reg(TEX1, 0x60); reg(CLAMP_, 5); reg(DTHE, 1); onto(SMALL, 5, 320, 240, 1024, 1024); reg(FRAME, L(SMALL) | L(5) << 16 | L(2) << 24);
    FROM(me, 10, 10, 9); flat(0, 0, 320, 240, 1, 1, 641, 481, 0x80808080, 0x110); reg(DTHE, 0); onto(me, 10, WIDE, TALL, WIDE/2, TALL/2); sent();
}
/* ---- the disc: the director's rows, forty megabytes, are read while the demo runs, and wait here for a few seconds */
#define LOT (256*1024)
#define LOTS 20
static u8 ring[LOTS][LOT] __attribute__((aligned(64))); static int ring_has[LOTS], ring_next = -1; static u32 rows_at; static sceCdRMode mode = { 0, SCECdSpinNom, SCECdSecS2048, 0 };
static void from_disc(int b, int wait) {       /* keeps the lots from b on coming, one at a time */
    for (;;) {
        if (ring_next >= 0 && !sceCdSync(1)) { if (sceCdGetError() == SCECdErNO) ring_has[ring_next%LOTS] = ring_next; ring_next = -1; }
        if (ring_next < 0) for (int k = b; k < b+LOTS && k < (int)H->blocks; k++) if (ring_has[k%LOTS] != k) { ring_has[k%LOTS] = -1; if (sceCdRead(rows_at+k*(LOT/2048), LOT/2048, ring[k%LOTS], &mode)) ring_next = k; break; }
        if (!wait || ring_has[b%LOTS] == b) return;
    }
}
static u8 *whole(const char *name, u32 *size, u32 *lsn) {          /* a file of the disc, all in memory; or only where it lies */
    sceCdlFILE f; if (!sceCdSearchFile(&f, name)) { printf("the disc has no %s\n", name); for (;;); } if (lsn) { *lsn = f.lsn; return 0; }
    int n = (f.size+2047)/2048; u8 *o = memalign(64, n*2048); if (!o) { printf("no room for %s\n", name); for (;;); } if (size) *size = f.size;
    do { while (!sceCdRead(f.lsn, n, o, &mode)); sceCdSync(0); } while (sceCdGetError() != SCECdErNO); return o;
}
static void picture(int n) {
    const u32 *at = AT(H->row_at); from_disc(at[n] >> 16, 1); R = (const Row *)(ring[(at[n] >> 16)%LOTS]+(at[n] & 0xffff)*16); M = &R->mood; now_t = M->t; last_look = 0; memcpy(E, R->eye, 12); memcpy(V, R->r, 36); p = room[frame_]; arm = 0; corners_ = vu_ = 0; open_();
    int me = SCREEN+(frame_ ? 150 : 0); u32 f = R->fogged; regs(); reg(PRMODECONT, 1); reg(COLCLAMP, 1); reg(DTHE, 0); reg(0x44, 0x7340516273625140ull & 0x7777777777777777ull); reg(PABE, 0); reg(FBA, 0); reg(TEXA, L(128) << 32 | 0); reg(FOGCOL, L(f >> 16 & 255) | L(f & 0xff00) | L(f & 255) << 16); onto(me, 10, WIDE, TALL, WIDE/2, TALL/2);
    reg(TEST, 0x30000); reg(ZBUF, L(DEPTH) | L(1) << 24); reg(PRIM, 6); reg(RGBAQ, L(f >> 16 & 255) | L(f & 0xff00) | L(f & 255) << 16); reg(XYZ2, L((2048-WIDE/2)*16) | L((2048-TALL/2)*16) << 16); reg(XYZ2, L((2048+WIDE/2)*16) | L((2048+TALL/2)*16) << 16); sent();
    while ((u32)p & 15) *p++ = 0;
    p[0] = VIF(3, 0, 32); p[1] = VIF(2, 0, 496); p[2] = p[3] = 0; p += 4;
    const Item *it = (const Item *)(R+1), *e = it+R->items; int wet = 0;       /* first what hides, then the sea, then what shows through */
    for (; it < e; it++) { if (it->flags & 4 && !wet) { wet = 1; FROM_HERE; sea(); SPENT(0); last_look = 0; FROM_HERE; sky_of(); SPENT(1); glance(); } solid(it); }
    if (!wet) { sea(); last_look = 0; sky_of(); }
    FROM_HERE; mirror = 1; wind(); SPENT(2);
    finish(); shut(); p[0] = 7u << 28; p[1] = p[2] = p[3] = 0; p += 4;
}

static volatile int beats; static int beat(int c) { beats++; ExitHandler(); return 0; }
static void rest(void) { int b = beats; while (b == beats); }          /* until the television begins again; the kit's own way would forget that the GS had finished */
static void programs(void) {
    p = room[0]; open_(); int n = micro_end-micro_begin;
    for (int i = 0; i < n; i += 512) { int m = n-i < 512 ? n-i : 512; m = (m+3) & ~3; p[0] = p[1] = 0; p[2] = FLUSHE; p[3] = VIF(0x4a, m/2, i/2); memcpy(p+4, micro_begin+i, m*4); p += 4+m; }
    shut(); p[0] = 7u << 28; p[1] = p[2] = p[3] = 0; p += 4;
}
static void go(void *at) { FlushCache(0); REG(0x10009020) = 0; REG(0x10009030) = (u32)at & 0x1fffffff; REG64(0x12001000) = 2; __asm__("sync.l"); CHCR = 0x105; }
static int drawn(void) { return !(CHCR & 0x100) && REG64(0x12001000) & 2; }
static void show(int f) { REG64(0x12000070) = REG64(0x12000090) = L(SCREEN+(f ? 150 : 0)) | L(10) << 9; }
static void shot(int f) {               /* reads the picture back from the GS, a strip at a time, the DMA going the other way */
    static u8 pic[WIDE*32*4] __attribute__((aligned(64))); static u32 list[64] __attribute__((aligned(64))); int d = open("host:shot.raw", O_WRONLY | O_CREAT | O_TRUNC, 0666);
    for (int y = 0; y < TALL; y += 32) {
        p = list; open_(); regs(); reg(BITBLT, L(PAGES(SCREEN+(f ? 150 : 0))) | L(10) << 16); reg(TRXPOS, L(y) << 16); reg(TRXREG, L(WIDE) | L(32) << 32); reg(FINISH, 0); reg(TRXDIR, 1); sent(); shut(); p[0] = 7u << 28; p[1] = p[2] = p[3] = 0; go(list); while (!drawn());
        REG(0x10003c00) = 1 << 23; REG64(0x12001040) = 1; REG(0x10009010) = (u32)pic & 0x1fffffff; REG(0x10009020) = sizeof pic/16; __asm__("sync.l"); CHCR = 0x100; while (CHCR & 0x100); REG(0x10003c00) = 0; REG64(0x12001040) = 0; FlushCache(0); write(d, pic, sizeof pic);
    }
    close(d);
}
#define IOP(a) (*(volatile u32 *)(0xbc000000+(a)))
static u32 player; static void set_iop(int k, u32 v) { DIntr(); ee_kmode_enter(); IOP(player+k*4) = v; ee_kmode_exit(); EIntr(); }
static u32 get_iop(int k) { DIntr(); ee_kmode_enter(); u32 v = IOP(player+k*4); ee_kmode_exit(); EIntr(); return v; }
static void music(void) {
    int r; u32 tune_size; u8 *tune = whole("\\SONG.BIN;1", &tune_size, 0); sbv_patch_enable_lmb(); SifInitIopHeap(); int a = SifExecModuleBuffer(libsd_irx, libsd_irx_size, 0, 0, &r); player = (u32)SifAllocIopHeap(tune_size); if (!player) { printf("no room for the song\n"); return; }
    SifDmaTransfer_t t = { tune, (void *)player, (tune_size+63) & ~63, 0 }; FlushCache(0); int id = SifSetDma(&t, 1); while (SifDmaStat(id) >= 0); char s[16]; sprintf(s, "%x", (int)player); free(tune); int b = SifExecModuleBuffer(song_irx, song_irx_size, strlen(s)+1, s, &r); printf("sound %d %d at %s\n", a, b, s);
    for (int i = 0; i < 300 && get_iop(0) != 2; i++) graph_wait_vsync();
}
int main(void) {
    for (int i = 0; i < 1280; i++) sines[i] = sinf(i*6.2831853f/1024);
    SifInitRpc(0); const u32 *P[8] = { micro_posed, micro_plain, micro_baked, micro_gleam, micro_gleamp, micro_glass, micro_dots, micro_lamp }; memcpy(PROGRAM, P, sizeof P); u32 s = 7; for (int i = 0; i < 4096*4; i++) { s = s*1664525+1013904223; ((float *)chance)[i] = (s >> 8)/16777216.f; }
    sceCdInit(SCECdINIT); sceCdDiskReady(0); blob = whole("\\SCENES.BIN;1", 0, 0); whole("\\ROWS.BIN;1", 0, &rows_at); for (int i = 0; i < LOTS; i++) ring_has[i] = -1;
    music(); graph_initialize(0, WIDE, TALL, 0, 0, 0); graph_set_mode(GRAPH_MODE_NONINTERLACED, GRAPH_MODE_HDTV_480P, GRAPH_MODE_FRAME, GRAPH_DISABLE); graph_set_screen(0, 0, WIDE, TALL); REG64(0x12000080) = REG64(0x120000a0) = L(232+80) | L(35) << 12 | L(1) << 23 | L(1279) << 32 | L(479) << 44; graph_set_bgcolor(0, 0, 0);          /* 640 points in the middle of the 720 */ graph_enable_output(); graph_add_vsync_handler(beat);
    REG(0x10003c10) = 1; REG(0x10003c10) = 0; programs(); go(room[0]); while (CHCR & 0x100); talk.pictures = H->pictures; printf("the demo begins, %d pictures\n", (int)H->pictures);
    { const u32 *at = AT(H->row_at); from_disc(0, 1); for (int i = 1; i < LOTS && i < (int)H->blocks; i++) while (ring_has[i] != i) from_disc(0, 0); (void)at; }
    int start = beats+2, was = -1, asked = 0, sent_ = 0; set_iop(0, 3);
    for (;;) {
        u32 t0; int n; if (asked && !talk.ask) { asked = 0; start = beats+2; was = -1; talk.late = 0; for (int i = 0; i < LOTS && i < (int)H->blocks; i++) while (ring_has[i] != i) from_disc(0, 0); start = beats+2; set_iop(0, 4); }
        if (talk.ask) { if (!asked) set_iop(0, 1); n = talk.ask-1; asked = 1; } else { n = beats-start; if (n < 0) n = 0; if (n <= was) n = was+1; if (was >= 0 && n > was+1) talk.late += n-was-1; if (n >= (int)H->pictures) n = H->pictures-1; }
        if (asked && n == was && !talk.shot) { rest(); continue; }
        from_disc(((const u32 *)AT(H->row_at))[n] >> 16, 1); __asm__ __volatile__("mfc0 %0, $9" : "=r"(t0)); picture(n); u32 t1; __asm__ __volatile__("mfc0 %0, $9" : "=r"(t1)); talk.busy = (t1-t0)/295; talk.corners = corners_; talk.vu = vu_/295; talk.bytes = (p-room[frame_])*4;
        from_disc(((const u32 *)AT(H->row_at))[n] >> 16, 0); while (sent_ && !drawn()); sent_ = 1; rest(); if (sent_) show(!frame_);
        FROM_HERE; go(room[frame_]); if (asked) { while (!drawn()); SPENT(3); rest(); show(frame_); if (talk.shot) { shot(frame_); talk.shot = 0; } }
        frame_ = !frame_; was = n; talk.now = n+1;
    }
}
