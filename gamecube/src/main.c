/* The GameCube's demo: sixty times a second it reads the director's row and paints it. What the rows and the solids look like is
   written by gen/data.py. */
#include <gccore.h>
#include <ogc/lwp_watchdog.h>
#include <string.h>
#include <malloc.h>
#include <math.h>
#include <unistd.h>
#include "disc.h"
extern volatile u32 song_go, song_tick, song_want, song_busy; extern volatile float song_muffle; void song_start(void);
enum { LIT = 1, BLEND = 2, ADD = 4, NOFOG = 32, CLAMP = 256, GLASS = 4096, WET = 8192, FROST = 16384, FLOWS = 32768 };
enum { SOFT = 2, CASTS = 8, UNSEEN = 16, MIRRORED = 32, GOLD = 64, DRY = 128, DOUBLED = 256, FLOOR = 512 };
typedef struct { float r; u32 parts, at, pad; } Solid;
typedef struct { u32 kind; s32 pic; u32 corners, a, b, list, bytes, pose, soft; } Part;
typedef struct { u16 w, h; u32 fmt, mips, at; } Pic;
typedef struct { float x, y, z; u16 solid, flags; u32 color; s16 m[9]; u16 size; s16 curl, phase; u16 k, pad; } Item;
typedef struct { float many, at[3], wide, tall, speed, size, look, c[4], pad; } Motes;
typedef struct {
    float eye[3], R[9], sun[3], warm[3], amb[3], sky[3], lamp[3], lampc[3], lampr, fogc[3], fog0, fog1, sc[3], sr, probe[3], probe_on, t, level, sea, caust, bloom, muffle, over[4], word;
    Motes a, b; float shoal[10];
    float net, netk, heaven, tint[3], mirror, mirror_y, shine, torch, torch_at[3], torch_near, torch_far, torch_wide, edge, level2, sway, flow; struct { float many, t, at[3], wide, tall, size; } lan; struct { float at[3], age, c[3], size; } burst[6]; u32 many;
} Row;
typedef struct { u32 magic, solids, solid_at, pics, pic_at, words, word_at, fixed[9]; } Head;
/* what all scenes share comes first, then this scene's own: both the numbers and the places say which */
static const u8 *own; static inline void *AT(u32 o) { return (void *)(o >> 31 ? shared+(o & 0x7fffffff) : own+o); }
static const Head *H, *G; static const Solid *S0, *S1; static const u32 *W; static const Row *R; static const Item *I;
/* spoken to from outside, by shoot.py and film.py, which look for the four words */
struct { u32 magic[4]; volatile u32 ask, now, pictures, late, busy, corners, song, fb, gpu, heavy, waits, room, free; } talk __attribute__((aligned(32))) = { { 0x41584f47, 0x43544c4b, 0x5a17c0de, 0x9abcdef1 } };

static GXTexObj *pics; static GXTexObj t_mirror, t_half, t_shadow, t_probe, t_glow[2], t_ramp; static void *fifo, *xfb[2], *b_half, *b_mirror, *b_shadow, *b_probe, *b_glow[2]; static u8 ramp[32*8*32] __attribute__((aligned(32)));
static Mtx view, wview, lightm, depthm, causm[2]; static Mtx44 proj; static float eye_[3]; static int shader, pass, item_no; static u32 corners_;
static GXColor rgb(const float *c, float k) { GXColor o; u8 *q = &o.r; for (int i = 0; i < 3; i++) { float v = c[i]*k*255; q[i] = v < 0 ? 0 : v > 255 ? 255 : v; } o.a = 255; return o; }
static const float IDENTITY[3][4] = { { 1, 0, 0, 0 }, { 0, 1, 0, 0 }, { 0, 0, 1, 0 } };

/* ---- the ways of painting: what the sixteen stages of the TEV do */
static void st(int s, int coord, int map, int chan, int a, int b, int c, int d, int scale, int reg) {
    GX_SetTevOrder(s, coord, map, chan); GX_SetTevColorIn(s, a, b, c, d); GX_SetTevColorOp(s, GX_TEV_ADD, GX_TB_ZERO, scale, GX_TRUE, reg);
    GX_SetTevAlphaIn(s, GX_CA_ZERO, GX_CA_ZERO, GX_CA_ZERO, GX_CA_APREV); GX_SetTevAlphaOp(s, GX_TEV_ADD, GX_TB_ZERO, GX_CS_SCALE_1, GX_TRUE, GX_TEVPREV); GX_SetTevDirect(s);
}
#define NC GX_TEXCOORDNULL
#define NM GX_TEXMAP_NULL
#define NR GX_COLORNULL
#define ZZ GX_CC_ZERO
#define PV GX_TEVPREV
enum { NONE, SOLID, SOLID_WET, SOLID_GOLD, SOLID_FLOOR, PLAIN, PLAIN_BARE, LENS, SURFACE, SHADOW };
static void lights_on(int lit) {
    if (!lit) { GX_SetNumChans(1); GX_SetChanCtrl(GX_COLOR0A0, GX_DISABLE, GX_SRC_REG, GX_SRC_VTX, GX_LIGHTNULL, GX_DF_NONE, GX_AF_NONE); return; }
    GX_SetNumChans(2); GX_SetChanCtrl(GX_COLOR0, GX_ENABLE, GX_SRC_REG, GX_SRC_VTX, GX_LIGHT0 | GX_LIGHT1, GX_DF_CLAMP, GX_AF_SPOT); GX_SetChanCtrl(GX_ALPHA0, GX_DISABLE, GX_SRC_REG, GX_SRC_VTX, GX_LIGHTNULL, GX_DF_NONE, GX_AF_NONE);
    GX_SetChanCtrl(GX_COLOR1, GX_ENABLE, GX_SRC_REG, GX_SRC_VTX, GX_LIGHT2, GX_DF_CLAMP, GX_AF_SPOT); GX_SetChanCtrl(GX_ALPHA1, GX_DISABLE, GX_SRC_REG, GX_SRC_VTX, GX_LIGHTNULL, GX_DF_NONE, GX_AF_NONE);
    GXColor black = { 0, 0, 0, 255 }; GX_SetChanAmbColor(GX_COLOR1A1, black);
}
static void use(int s) {
    if (s == shader) return;
    shader = s;
    GX_SetNumIndStages(0);
    switch (s) {
    case SOLID: case SOLID_WET: case SOLID_GOLD: case SOLID_FLOOR:
        lights_on(1); GX_SetNumTexGens(7); GX_SetTexCoordGen(GX_TEXCOORD0, GX_TG_MTX2x4, GX_TG_TEX0, GX_TEXMTX0); GX_SetTexCoordGen(GX_TEXCOORD1, GX_TG_MTX3x4, GX_TG_POS, GX_TEXMTX1); GX_SetTexCoordGen(GX_TEXCOORD2, GX_TG_MTX3x4, GX_TG_POS, GX_TEXMTX2);
        GX_SetTexCoordGen(GX_TEXCOORD3, GX_TG_MTX3x4, GX_TG_POS, GX_TEXMTX3); GX_SetTexCoordGen(GX_TEXCOORD4, GX_TG_MTX3x4, GX_TG_POS, GX_TEXMTX4); if (s == SOLID_FLOOR) GX_SetTexCoordGen(GX_TEXCOORD5, GX_TG_MTX3x4, GX_TG_POS, GX_TEXMTX5); else GX_SetTexCoordGen(GX_TEXCOORD5, GX_TG_MTX2x4, GX_TG_NRM, GX_TEXMTX5);
        GX_SetNumTevStages(s == SOLID ? 10 : 11); int n = 0; GX_SetTexCoordGen(GX_TEXCOORD6, GX_TG_MTX3x4, GX_TG_POS, GX_TEXMTX6);
        /* is this corner nearer to the sun than what the sun saw there? the map of the depths is asked, and the ramp says how deep we are */
        for (int i = 0; i < 2; i++) {           /* twice, side by side: the edge is softer */
            st(n++, i ? GX_TEXCOORD6 : GX_TEXCOORD3, GX_TEXMAP2, NR, ZZ, ZZ, ZZ, GX_CC_TEXC, GX_CS_SCALE_1, GX_TEVREG0);
            st(n, GX_TEXCOORD4, GX_TEXMAP3, NR, GX_CC_C0, GX_CC_TEXC, GX_CC_KONST, i ? GX_CC_C1 : ZZ, GX_CS_SCALE_1, i ? GX_TEVREG0 : GX_TEVREG1); GX_SetTevKColorSel(n, GX_TEV_KCSEL_1_2); GX_SetTevColorOp(n++, GX_TEV_COMP_R8_GT, GX_TB_ZERO, GX_CS_SCALE_1, GX_TRUE, i ? GX_TEVREG0 : GX_TEVREG1);
        }
        /* the light that the waves gather: two pictures that slide one over the other */
        st(4, GX_TEXCOORD1, GX_TEXMAP1, NR, ZZ, GX_CC_C0, GX_CC_TEXC, ZZ, GX_CS_SCALE_1, GX_TEVREG1);
        st(5, GX_TEXCOORD2, GX_TEXMAP1, NR, ZZ, GX_CC_C1, GX_CC_TEXC, ZZ, GX_CS_SCALE_4, GX_TEVREG1);
        st(6, NC, NM, GX_COLOR1A1, ZZ, GX_CC_C1, GX_CC_RASC, ZZ, GX_CS_SCALE_1, PV);
        GX_SetTevAlphaIn(6, GX_CA_ZERO, GX_CA_ZERO, GX_CA_ZERO, GX_CA_ZERO);
        st(7, NC, NM, GX_COLOR0A0, GX_CC_CPREV, ZZ, ZZ, GX_CC_RASC, GX_CS_SCALE_1, PV); GX_SetTevKAlphaSel(7, GX_TEV_KASEL_K0_A); GX_SetTevAlphaIn(7, GX_CA_ZERO, GX_CA_RASA, GX_CA_KONST, GX_CA_ZERO);
        st(8, GX_TEXCOORD0, GX_TEXMAP0, NR, ZZ, GX_CC_CPREV, GX_CC_TEXC, ZZ, GX_CS_SCALE_2, PV);
        if (s != SOLID) {               /* what stands round it, seen in the gold; on a wet skin only a sheen, as strong as the light is */
            st(9, GX_TEXCOORD5, GX_TEXMAP4, NR, ZZ, GX_CC_TEXC, GX_CC_KONST, ZZ, GX_CS_SCALE_1, GX_TEVREG2); GX_SetTevKColorSel(9, GX_TEV_KCSEL_K2);
            st(10, NC, NM, NR, ZZ, GX_CC_CPREV, GX_CC_KONST, GX_CC_C2, GX_CS_SCALE_1, PV); GX_SetTevKColorSel(10, GX_TEV_KCSEL_K0);
        } else { st(9, NC, NM, NR, ZZ, GX_CC_CPREV, GX_CC_KONST, ZZ, GX_CS_SCALE_1, PV); GX_SetTevKColorSel(9, GX_TEV_KCSEL_K0); }
        break;
    case PLAIN: case PLAIN_BARE:
        lights_on(0); GX_SetNumTexGens(s == PLAIN); GX_SetTexCoordGen(GX_TEXCOORD0, GX_TG_MTX2x4, GX_TG_TEX0, GX_TEXMTX0); GX_SetNumTevStages(2);
        if (s == PLAIN) { st(0, GX_TEXCOORD0, GX_TEXMAP0, GX_COLOR0A0, ZZ, GX_CC_TEXC, GX_CC_RASC, ZZ, GX_CS_SCALE_1, PV); GX_SetTevAlphaIn(0, GX_CA_ZERO, GX_CA_TEXA, GX_CA_RASA, GX_CA_ZERO); }
        else { st(0, NC, NM, GX_COLOR0A0, ZZ, ZZ, ZZ, GX_CC_RASC, GX_CS_SCALE_1, PV); GX_SetTevAlphaIn(0, GX_CA_ZERO, GX_CA_ZERO, GX_CA_ZERO, GX_CA_RASA); }
        st(1, NC, NM, NR, ZZ, GX_CC_CPREV, GX_CC_KONST, ZZ, GX_CS_SCALE_1, PV); GX_SetTevKColorSel(1, GX_TEV_KCSEL_K0); GX_SetTevKAlphaSel(1, GX_TEV_KASEL_K0_A); GX_SetTevAlphaIn(1, GX_CA_ZERO, GX_CA_APREV, GX_CA_KONST, GX_CA_ZERO);
        break;
    case LENS:          /* a bubble: what is behind it, from another place, and the soap */
        lights_on(0); GX_SetNumTexGens(2); GX_SetTexCoordGen(GX_TEXCOORD0, GX_TG_MTX3x4, GX_TG_POS, GX_TEXMTX1); GX_SetTexCoordGen(GX_TEXCOORD1, GX_TG_MTX2x4, GX_TG_NRM, GX_TEXMTX5); GX_SetNumTevStages(2);
        st(0, GX_TEXCOORD0, GX_TEXMAP0, NR, ZZ, GX_CC_TEXC, GX_CC_KONST, ZZ, GX_CS_SCALE_1, PV); GX_SetTevKColorSel(0, GX_TEV_KCSEL_1); GX_SetTevKAlphaSel(0, GX_TEV_KASEL_K0_A); GX_SetTevAlphaIn(0, GX_CA_ZERO, GX_CA_ZERO, GX_CA_ZERO, GX_CA_KONST);
        st(1, GX_TEXCOORD1, GX_TEXMAP1, NR, GX_CC_CPREV, GX_CC_TEXC, GX_CC_TEXA, ZZ, GX_CS_SCALE_1, PV); break;
    case SURFACE:       /* the sea: what is under it, or over it, bent by the ripples; and the sky */
        lights_on(0); GX_SetNumTexGens(3); GX_SetTexCoordGen(GX_TEXCOORD0, GX_TG_MTX2x4, GX_TG_TEX0, GX_IDENTITY); GX_SetTexCoordGen(GX_TEXCOORD1, GX_TG_MTX2x4, GX_TG_TEX1, GX_IDENTITY); GX_SetTexCoordGen(GX_TEXCOORD2, GX_TG_MTX2x4, GX_TG_POS, GX_TEXMTX1); GX_SetNumTevStages(3);
        st(0, GX_TEXCOORD0, GX_TEXMAP0, NR, ZZ, GX_CC_TEXC, GX_CC_KONST, ZZ, GX_CS_SCALE_1, PV); GX_SetTevKColorSel(0, GX_TEV_KCSEL_K1); GX_SetTevAlphaIn(0, GX_CA_ZERO, GX_CA_ZERO, GX_CA_ZERO, GX_CA_ZERO);
        st(1, GX_TEXCOORD1, GX_TEXMAP1, GX_COLOR0A0, GX_CC_CPREV, GX_CC_TEXC, GX_CC_RASA, ZZ, GX_CS_SCALE_1, PV);
        st(2, NC, NM, GX_COLOR0A0, ZZ, ZZ, ZZ, GX_CC_CPREV, GX_CS_SCALE_1, PV); GX_SetTevColorIn(2, ZZ, GX_CC_RASC, GX_CC_ONE, GX_CC_CPREV); GX_SetTevAlphaIn(2, GX_CA_ZERO, GX_CA_ZERO, GX_CA_ZERO, GX_CA_KONST); GX_SetTevKAlphaSel(2, GX_TEV_KASEL_1);
        GX_SetNumIndStages(1); GX_SetIndTexOrder(GX_INDTEXSTAGE0, GX_TEXCOORD2, GX_TEXMAP3); GX_SetIndTexCoordScale(GX_INDTEXSTAGE0, GX_ITS_1, GX_ITS_1);
        GX_SetTevIndWarp(0, GX_INDTEXSTAGE0, GX_TRUE, GX_FALSE, GX_ITM_0); GX_SetTevIndWarp(1, GX_INDTEXSTAGE0, GX_TRUE, GX_FALSE, GX_ITM_1); break;
    case SHADOW:
        lights_on(0); GX_SetNumTexGens(0); GX_SetNumTevStages(1); st(0, NC, NM, GX_COLOR0A0, ZZ, ZZ, ZZ, GX_CC_RASC, GX_CS_SCALE_1, PV); break;
    }
}
static int flows_ = -1; static void flows(int on) { if (on == flows_) return; flows_ = on; Mtx m = { { 1, 0, 0, 0 }, { 0, 1, 0, on ? fmodf(-R->t*R->flow, 1) : 0 }, { 0, 0, 1, 0 } }; GX_LoadTexMtxImm(m, GX_TEXMTX0, GX_MTX2x4); }
static int blend_;
static void blend(int k) {          /* 0 covers, 1 lets through, 2 adds */
    if (k == blend_) return;
    blend_ = k; GX_SetBlendMode(k ? GX_BM_BLEND : GX_BM_NONE, GX_BL_SRCALPHA, k == 2 ? GX_BL_ONE : GX_BL_INVSRCALPHA, GX_LO_CLEAR); GX_SetZMode(GX_TRUE, GX_LEQUAL, k ? GX_FALSE : GX_TRUE);
    if (k) GX_SetAlphaCompare(GX_GREATER, 0, GX_AOP_AND, GX_ALWAYS, 0); else GX_SetAlphaCompare(GX_ALWAYS, 0, GX_AOP_AND, GX_ALWAYS, 0);
}
static int fog_ = -1;
static void fog(int on) { if (on == fog_) return; fog_ = on; GXColor c = rgb(R->fogc, 1); if (on == 2) c.r = c.g = c.b = 0; GX_SetFog(on ? GX_FOG_LIN : GX_FOG_NONE, R->fog0, R->fog1, 12, 26000, c); }

/* ---- solids */
static void vertex_is(int indexed) {
    GX_ClearVtxDesc();
    if (indexed > 0) { GX_SetVtxDesc(GX_VA_POS, GX_INDEX16); GX_SetVtxDesc(GX_VA_NRM, GX_INDEX16); GX_SetVtxDesc(GX_VA_CLR0, GX_INDEX16); GX_SetVtxDesc(GX_VA_CLR1, GX_INDEX16); GX_SetVtxDesc(GX_VA_TEX0, GX_INDEX16); }
    else { GX_SetVtxDesc(GX_VA_POS, GX_DIRECT); GX_SetVtxDesc(GX_VA_CLR0, GX_DIRECT); GX_SetVtxDesc(GX_VA_TEX0, GX_DIRECT); if (indexed < 0) GX_SetVtxDesc(GX_VA_TEX1, GX_DIRECT); }
}
#define ROOM (1600*1024)
static u8 *room[2]; static u32 room_at; static int side; static const float *done[600][4];
static float *some(u32 n) { u32 b = (n+31) & ~31; if (room_at+b > ROOM) return 0; float *o = (float *)(room[side]+room_at); room_at += b; return o; }
static const float *posed(const Item *it, const Part *q, int j) {
    const float *a = AT(q->a); if (!q->pose && !q->soft) return a;
    int n = item_no < 600 && j < 4; if (n && done[item_no][j]) return done[item_no][j];
    float *o = some(q->corners*24), *w = o; if (!o) return a;
    if (q->soft) {
        float curl = it->curl/1000.f, ph = it->phase/1000.f, much = it->k/255.f, x = 0, y = 0, line[34][4]; const float LONG = 330/32.f; const float *c = AT(q->soft);
        for (int i = 0; i <= 32; i++) { float u = i/32.f, g = -.35f*curl+curl*2.7f*u*u+much*(1.1f*u*sinf(ph-u*4.2f)+.5f*u*u*sinf(ph*1.7f-u*7)); line[i][0] = x; line[i][1] = y; line[i][2] = sinf(g); line[i][3] = cosf(g); x += line[i][2]*LONG; y += line[i][3]*LONG; }
        for (int i = q->corners; i--; c += 6, w += 6) { float u = c[0]*31.99f; int k = u; u -= k; const float *g = line[k], *h = line[k+1]; float sn = g[2]+(h[2]-g[2])*u, cs = g[3]+(h[3]-g[3])*u; w[0] = g[0]+(h[0]-g[0])*u+cs*c[1]; w[1] = g[1]+(h[1]-g[1])*u-sn*c[1]; w[2] = c[2]; w[3] = cs*c[3]+sn*c[4]; w[4] = cs*c[4]-sn*c[3]; w[5] = c[5]; }
    } else { const float *b = AT(q->pose); float k = it->k/255.f; for (int i = q->corners; i--; a += 6, b += 6, w += 6) { w[0] = a[0]+(b[0]-a[0])*k; w[1] = a[1]+(b[1]-a[1])*k; w[2] = a[2]+(b[2]-a[2])*k; w[3] = a[3]+(b[3]-a[3])*k; w[4] = a[4]+(b[4]-a[4])*k; w[5] = a[5]+(b[5]-a[5])*k; } }
    DCFlushRange(o, q->corners*24); if (n) done[item_no][j] = o; return o;
}
static GXColor sheen;
static void draw(const Item *it) {
    const Solid *s = it->solid < G->solids ? &S0[it->solid] : &S1[it->solid-G->solids]; Mtx m, mv, n, x; float k = it->size/256.f; GXColor c = { it->color >> 24, it->color >> 16, it->color >> 8, it->color };
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m[i][j] = it->m[i*3+j]/8192.f;
    m[0][3] = m[1][3] = m[2][3] = 0; guMtxConcat(view, m, n); n[0][3] = n[1][3] = n[2][3] = 0;
    for (int i = 0; i < 3; i++) { for (int j = 0; j < 3; j++) m[i][j] *= k; m[i][3] = (&it->x)[i]; }
    guMtxConcat(view, m, mv); GX_LoadPosMtxImm(mv, GX_PNMTX0); GX_LoadNrmMtxImm(n, GX_PNMTX0);
    const Part *q = AT(s->at); int lit = 0;
    if (pass) GX_SetTevKColor(GX_KCOLOR0, c);
    for (int j = 0; j < (int)s->parts; j++, q++) {
        if (pass == 0) { if (!(q->kind & LIT)) continue; use(SHADOW); }
        else if (q->kind & LIT) {
            use(pass != 2 ? SOLID : it->flags & FLOOR ? SOLID_FLOOR : it->flags & GOLD ? SOLID_GOLD : q->kind & WET ? SOLID_WET : SOLID); flows(!!(q->kind & FLOWS)); blend(c.a < 255 ? 1 : 0); fog(1);
            GX_LoadTexObj(&pics[q->pic < 0 ? H->fixed[0] : q->pic], GX_TEXMAP0); GX_LoadTexObj(&pics[it->flags & DRY ? H->fixed[1] : (int)R->net], GX_TEXMAP1); GX_LoadTexObj(it->flags & FLOOR ? &t_mirror : it->flags & GOLD ? &t_probe : &pics[H->fixed[3]], GX_TEXMAP4);
            if (it->flags & (FLOOR | GOLD)) { float k = R->shine; GXColor g = { 255, 200, 96, 255 }, f = { 255*k, 255*k, 255*k, 255 }; GX_SetTevKColor(GX_KCOLOR2, it->flags & FLOOR ? f : g); } else if (q->kind & WET) GX_SetTevKColor(GX_KCOLOR2, sheen);
            if (!lit++) {
                for (int i = 0; i < 2; i++) { guMtxConcat(causm[i], m, x); GX_LoadTexMtxImm(x, i ? GX_TEXMTX2 : GX_TEXMTX1, i ? GX_MTX2x4 : GX_MTX3x4); }
                guMtxConcat(lightm, m, x); GX_LoadTexMtxImm(x, GX_TEXMTX3, GX_MTX3x4); for (int e = 0; e < 4; e++) { x[0][e] += x[2][e]*(1.3f/512); x[1][e] += x[2][e]*(1.3f/512); } GX_LoadTexMtxImm(x, GX_TEXMTX6, GX_MTX3x4); guMtxConcat(depthm, m, x); GX_LoadTexMtxImm(x, GX_TEXMTX4, GX_MTX3x4);
                if (it->flags & FLOOR && pass == 2) { const Mtx f = { { .5f*proj[0][0], 0, -.5f, 0 }, { 0, -.5f*proj[1][1], -.5f, 0 }, { 0, 0, -1, 0 } }; guMtxConcat((void *)f, mv, x); GX_LoadTexMtxImm(x, GX_TEXMTX5, GX_MTX3x4); }
                else {
                    for (int i = 0; i < 2; i++) { for (int e = 0; e < 3; e++) x[i][e] = n[i][e]*(i ? -.49f : .49f); x[i][3] = .5f; } GX_LoadTexMtxImm(x, GX_TEXMTX5, GX_MTX2x4); }
            }
        } else if (q->kind & GLASS) {
            if (pass != 2) continue;
            use(LENS); blend(1); fog(0); GX_LoadTexObj(&t_half, GX_TEXMAP0); int icy = q->kind & FROST; GX_LoadTexObj(&pics[H->fixed[icy ? 8 : 4]], GX_TEXMAP1); float squeeze = icy ? .93f : .55f;
            Mtx z; memcpy(z, mv, sizeof z); for (int i = 0; i < 2; i++) for (int e = 0; e < 3; e++) z[i][e] *= squeeze; for (int e = 0; e < 3; e++) z[2][e] = 0;
            const Mtx f = { { .5f*proj[0][0], 0, -.5f, 0 }, { 0, -.5f*proj[1][1], -.5f, 0 }, { 0, 0, -1, 0 } }; guMtxConcat((void *)f, z, x); GX_LoadTexMtxImm(x, GX_TEXMTX1, GX_MTX3x4);
            for (int i = 0; i < 2; i++) { for (int e = 0; e < 3; e++) x[i][e] = n[i][e]*(i ? -.49f : .49f); x[i][3] = .5f; } GX_LoadTexMtxImm(x, GX_TEXMTX5, GX_MTX2x4);
        } else { use(q->pic < 0 ? PLAIN_BARE : PLAIN); flows(!!(q->kind & FLOWS)); blend(q->kind & ADD ? 2 : q->kind & BLEND || c.a < 255 ? 1 : 0); fog(q->kind & NOFOG ? 0 : q->kind & ADD ? 2 : 1); if (q->pic >= 0) GX_LoadTexObj(&pics[q->pic], GX_TEXMAP0); }
        const float *a = posed(it, q, j); const u8 *b = AT(q->b);
        GX_SetArray(GX_VA_POS, (void *)a, 24); GX_SetArray(GX_VA_NRM, (void *)(a+3), 24); GX_SetArray(GX_VA_CLR0, (void *)b, 12); GX_SetArray(GX_VA_CLR1, (void *)b, 12); GX_SetArray(GX_VA_TEX0, (void *)(b+4), 12);
        GX_CallDispList(AT(q->list), q->bytes); corners_ += q->corners;
    }
}
/* ---- the lamps, as the eye sees them */
static void lamps(void) {
    float s[3]; for (int i = 0; i < 3; i++) { s[i] = R->amb[i]+.35f*R->sky[i]+(R->torch > 0 ? .06f : .45f)*R->warm[i]; if (s[i] > 1) s[i] = 1; } sheen = rgb(s, .42f);
    GXLightObj l; guVector v, w; GXColor c;
    GXColor amb = rgb(R->amb, .5f); GX_SetChanAmbColor(GX_COLOR0A0, amb);
    v.x = 0; v.y = 1e5f; v.z = 0; guVecMultiplySR(view, &v, &w); c = rgb(R->sky, .5f); GX_InitLightPos(&l, w.x, w.y, w.z); GX_InitLightColor(&l, c); GX_InitLightAttn(&l, 1, 0, 0, 1, 0, 0); GX_InitLightDir(&l, 0, 0, 1); GX_LoadLightObj(&l, GX_LIGHT0);
    v.x = R->lamp[0]; v.y = R->lamp[1]; v.z = R->lamp[2]; guVecMultiply(view, &v, &w); c = rgb(R->lampc, .5f); GX_InitLightPos(&l, w.x, w.y, w.z); GX_InitLightColor(&l, c); float r = R->lampr; GX_InitLightAttn(&l, 1, 0, 0, 1, 1/r, 3/(r*r)); GX_LoadLightObj(&l, GX_LIGHT1);
    v.x = R->sun[0]*1e5f; v.y = R->sun[1]*1e5f; v.z = R->sun[2]*1e5f; guVecMultiplySR(view, &v, &w); c = rgb(R->warm, .5f); GX_InitLightPos(&l, w.x, w.y, w.z); GX_InitLightColor(&l, c); GX_InitLightAttn(&l, 1, 0, 0, 1, 0, 0); GX_InitLightDir(&l, 0, 0, 1);
    if (R->torch > 0) { v.x = R->torch_at[0]; v.y = R->torch_at[1]; v.z = R->torch_at[2]; guVecMultiply(view, &v, &w); GX_InitLightPos(&l, w.x, w.y, w.z); r = R->torch_far*.55f; GX_InitLightAttn(&l, 1, 0, 0, 1, .6f/r, 1/(r*r)); }
    GX_LoadLightObj(&l, GX_LIGHT2);
}
static void copy(void *to, int w, int h, int fmt, int half) {
    blend(0); GX_SetColorUpdate(GX_TRUE); GX_SetZMode(GX_TRUE, GX_LEQUAL, GX_TRUE); GX_SetTexCopySrc(0, 0, w << half, h << half); GX_SetTexCopyDst(w, h, fmt, half); GX_CopyTex(to, half ? GX_FALSE : GX_TRUE); GX_PixModeSync(); GX_InvalidateTexAll();
}
static void window(int w, int h) { GX_SetViewport(0, 0, w, h, 0, 1); GX_SetScissor(0, 0, w, h); }
static void flat(void) { Mtx44 o; guOrtho(o, 0, 480, 0, 640, 0, 1); GX_LoadProjectionMtx(o, GX_ORTHOGRAPHIC); GX_LoadPosMtxImm((void *)IDENTITY, GX_PNMTX0); vertex_is(0); fog(0); GX_SetCullMode(GX_CULL_NONE); GX_SetZMode(GX_FALSE, GX_ALWAYS, GX_FALSE); }
static void sheet(float x0, float y0, float x1, float y1, u32 c, float u, float v, float du, float dv) {
    GX_Begin(GX_QUADS, GX_VTXFMT1, 4); GX_Position3f32(x0, y0, 0); GX_Color1u32(c); GX_TexCoord2f32(u, v); GX_Position3f32(x1, y0, 0); GX_Color1u32(c); GX_TexCoord2f32(u+du, v); GX_Position3f32(x1, y1, 0); GX_Color1u32(c); GX_TexCoord2f32(u+du, v+dv); GX_Position3f32(x0, y1, 0); GX_Color1u32(c); GX_TexCoord2f32(u, v+dv); GX_End();
}
static void white(void) { GXColor c = { 255, 255, 255, 255 }; GX_SetTevKColor(GX_KCOLOR0, c); }
/* ---- first what the sun sees: how far from it everything is */
static float bias;
static void torch(void) {         /* the same from a torch in somebody's hand: what is near to it throws a great shadow */
    guVector at = { R->torch_at[0], R->torch_at[1], R->torch_at[2] }, up = { 0, 1, 0 }, to = { at.x-R->sun[0]*100, at.y-R->sun[1]*100, at.z-R->sun[2]*100 }; guLookAt(view, &at, &up, &to); Mtx44 p; float n = R->torch_near, f = R->torch_far; guPerspective(p, R->torch_wide, 1, n, f); GX_LoadProjectionMtx(p, GX_PERSPECTIVE);
    for (int e = 0; e < 4; e++) { float x = view[0][e], y = view[1][e], z = view[2][e]; lightm[0][e] = .5f*p[0][0]*x-.5f*z; lightm[1][e] = -.5f*p[1][1]*y-.5f*z; lightm[2][e] = -z; depthm[0][e] = (p[2][2]-1+2.4f/256)*z+(e == 3 ? p[2][3] : 0); depthm[1][e] = -.5f*z; depthm[2][e] = -z; }
    memcpy(causm[0], lightm, sizeof lightm); memset(causm[1], 0, sizeof causm[1]); causm[1][0][3] = causm[1][1][3] = .5f;
}
static void shade(void) {
    if (R->torch > 0) torch(); else {
    float *L = (float *)R->sun, X[3], Y[3], C[3], D = 3000, r = R->sr; guVector u = { 0, 0, 1 }, l = { L[0], L[1], L[2] }, x, y; guVecCross(&u, &l, &x); guVecNormalize(&x); guVecCross(&l, &x, &y); X[0] = x.x; X[1] = x.y; X[2] = x.z; Y[0] = y.x; Y[1] = y.y; Y[2] = y.z; memcpy(C, R->sc, 12);
    float step = r/256; float cx = X[0]*C[0]+X[1]*C[1]+X[2]*C[2], cy = Y[0]*C[0]+Y[1]*C[1]+Y[2]*C[2], cz = L[0]*C[0]+L[1]*C[1]+L[2]*C[2]; cx = floorf(cx/step)*step; cy = floorf(cy/step)*step; cz = floorf(cz/64)*64;       /* by whole points, or the edges would crawl */
    for (int i = 0; i < 3; i++) { view[0][i] = X[i]; view[1][i] = Y[i]; view[2][i] = L[i]; lightm[0][i] = X[i]*.5f/r; lightm[1][i] = -Y[i]*.5f/r; lightm[2][i] = -L[i]*.5f/D; }
    view[0][3] = -cx; view[1][3] = -cy; view[2][3] = -cz-D; lightm[0][3] = .5f-cx*.5f/r; lightm[1][3] = .5f+cy*.5f/r; bias = 1.6f/256; lightm[2][3] = .5f+cz*.5f/D-bias;
    memset(depthm, 0, sizeof depthm); memcpy(depthm[0], lightm[2], 16); depthm[1][3] = .5f; depthm[2][3] = 1; lightm[2][0] = lightm[2][1] = lightm[2][2] = 0; lightm[2][3] = 1;
    Mtx44 o; guOrtho(o, r, -r, -r, r, 0, 2*D); GX_LoadProjectionMtx(o, GX_ORTHOGRAPHIC); }
    pass = 0; window(512, 512); GX_SetScissor(2, 2, 508, 508); vertex_is(1); GX_SetCullMode(GX_CULL_NONE); shader = NONE; fog(0); blend(0); GX_SetColorUpdate(GX_FALSE); GX_SetZMode(GX_TRUE, GX_LEQUAL, GX_TRUE);
    for (item_no = 0; item_no < (int)R->many; item_no++) if (I[item_no].flags & CASTS) draw(&I[item_no]);
    copy(b_shadow, 512, 512, GX_TF_Z8, 0);
}
/* ---- then what the gold sees */
static void mirror(void) {
    if (!R->probe_on) return;
    guVector at = { R->probe[0], R->probe[1], R->probe[2] }, up = { 0, 1, 0 }, to = { R->eye[0], R->eye[1]+40, R->eye[2] }; guLookAt(view, &at, &up, &to); Mtx44 p; guPerspective(p, 118, 1, 12, 26000); GX_LoadProjectionMtx(p, GX_PERSPECTIVE);
    pass = 1; window(128, 128); vertex_is(1); GX_SetCullMode(GX_CULL_FRONT); shader = NONE; lamps();
    for (item_no = 0; item_no < (int)R->many; item_no++) if (I[item_no].flags & MIRRORED) draw(&I[item_no]);
    copy(b_probe, 128, 128, GX_TF_RGB565, 0);
}
/* ---- what a still water or a polished floor shows: all of it upside down */
static void lanterns(void); static void bursts(void);
static void doubled(void) {
    if (R->mirror <= 0) return;
    memcpy(view, wview, sizeof view); for (int i = 0; i < 3; i++) { view[i][3] += 2*R->mirror_y*wview[i][1]; view[i][1] = -wview[i][1]; }
    GX_LoadProjectionMtx(proj, GX_PERSPECTIVE); pass = 3; window(320, 240); vertex_is(1); GX_SetCullMode(GX_CULL_BACK); shader = NONE; fog_ = blend_ = -1; lamps();
    for (item_no = 0; item_no < (int)R->many; item_no++) if (I[item_no].flags & DOUBLED) draw(&I[item_no]);
    lanterns(); bursts(); copy(b_mirror, 320, 240, GX_TF_RGB565, 0);
}
/* ---- the glow of what shone in the picture before this one */
static void glow(void) {
    if (R->bloom <= 0) return;
    flat(); shader = NONE; lights_on(0); blend(0); GX_SetZMode(GX_FALSE, GX_ALWAYS, GX_FALSE); GX_SetNumIndStages(0); GX_SetNumTexGens(1); GX_SetTexCoordGen(GX_TEXCOORD0, GX_TG_MTX2x4, GX_TG_TEX0, GX_IDENTITY);
    GX_SetNumTevStages(1); st(0, GX_TEXCOORD0, GX_TEXMAP0, NR, GX_CC_KONST, ZZ, ZZ, GX_CC_TEXC, GX_CS_SCALE_2, PV); GX_SetTevColorOp(0, GX_TEV_SUB, GX_TB_ZERO, GX_CS_SCALE_2, GX_TRUE, PV); GX_SetTevKColorSel(0, GX_TEV_KCSEL_5_8);
    window(160, 120); GX_LoadTexObj(&t_half, GX_TEXMAP0); sheet(0, 0, 640, 480, ~0, 0, 0, 1, 1); copy(b_glow[0], 160, 120, GX_TF_RGB565, 0);
    for (int i = 0; i < 4; i++) {
        float d = i+.5f; GX_SetNumTexGens(4); GX_SetNumTevStages(4); GX_SetZMode(GX_FALSE, GX_ALWAYS, GX_FALSE); GX_LoadTexObj(&t_glow[i & 1], GX_TEXMAP0);
        for (int e = 0; e < 4; e++) { Mtx m; memcpy(m, IDENTITY, sizeof m); m[0][2] = 0; m[0][3] = (e & 1 ? d : -d)/160; m[1][3] = (e & 2 ? d : -d)/120; GX_LoadTexMtxImm(m, GX_TEXMTX1+e*3, GX_MTX2x4); GX_SetTexCoordGen(GX_TEXCOORD0+e, GX_TG_MTX2x4, GX_TG_TEX0, GX_TEXMTX1+e*3); st(e, GX_TEXCOORD0+e, GX_TEXMAP0, NR, ZZ, GX_CC_TEXC, GX_CC_KONST, e ? GX_CC_CPREV : ZZ, GX_CS_SCALE_1, PV); GX_SetTevKColorSel(e, GX_TEV_KCSEL_1_4); }
        sheet(0, 0, 640, 480, ~0, 0, 0, 1, 1); copy(b_glow[!(i & 1)], 160, 120, GX_TF_RGB565, 0);
    }
}
/* ---- the sea's skin, seen from over and from under */
#define RINGS 34
#define TURNS 48
static float table[1024];
static inline float sn(float a) { return table[(int)(a*162.97466f+1048576) & 1023]; }
static float sea(float x, float z, float *gx, float *gz) {
    static const float K[6][4] = { { 24, .0042f, .0012f, 1.7f }, { 15, -.0031f, .0068f, 2.3f }, { 8, .0104f, .0061f, 3.0f }, { 4.5f, -.0131f, .0118f, 3.9f }, { 2.4f, .0247f, -.0088f, 5.1f }, { 1.5f, .0093f, .0338f, 6.0f } };
    float h = 0; *gx = *gz = 0; z += R->sway; for (int i = 0; i < 6; i++) { float a = K[i][1]*x+K[i][2]*z+K[i][3]*R->t, c = sn(a+1.5708f)*K[i][0]*R->sea; h += sn(a)*K[i][0]*R->sea; *gx += c*K[i][1]; *gz += c*K[i][2]; } return h;
}
typedef struct { float p[3]; u32 c; float a[2], b[2]; } Drop;
static Drop skin[RINGS+1][TURNS+1];
static void surface(float level, float lo, float hi) {
    if (R->sea <= 0) return;
    int still = R->mirror > 0;
    float h0, gx, gz; h0 = level+sea(eye_[0], eye_[2], &gx, &gz); int under = eye_[1] < h0; float far = 0, up = under ? -1 : 1;
    for (int i = 0; i <= RINGS; i++) {
        float r = far; far = i ? far*1.255f : 9;
        for (int j = 0; j <= TURNS; j++) {
            float a = j*(6.2831853f/TURNS)+(i & 1)*.065f, x = eye_[0]+sn(a+1.5708f)*r, z = eye_[2]+sn(a)*r, y = level+sea(x, z, &gx, &gz); if (r > 9000) y = level; if (z < lo) z = lo; if (z > hi) z = hi; Drop *d = &skin[i][j]; d->p[0] = x; d->p[1] = y; d->p[2] = z;
            float l = 1/sqrtf(1+gx*gx+gz*gz), nx = -gx*l*up, ny = l*up, nz = -gz*l*up, e[3] = { x-eye_[0], y-eye_[1], z-eye_[2] }, q = 1/sqrtf(e[0]*e[0]+e[1]*e[1]+e[2]*e[2]+1e-3f); e[0] *= q; e[1] *= q; e[2] *= q;
            float c = -(e[0]*nx+e[1]*ny+e[2]*nz); if (c < 0) c = 0; float f, o[3], bright = 0;
            if (!under) { float g = 1-c; f = .04f+.96f*g*g*g*g*g; o[0] = e[0]+2*c*nx; o[1] = fabsf(e[1]+2*c*ny); o[2] = e[2]+2*c*nz; }
            else {              /* out of the water the light bends: the whole sky is in a round window, and beyond it the sea is a mirror */
                float s2 = 1.77f*(1-c*c), w = 1-s2; if (w < 0) { f = 0; w = 0; } else { f = w*9; if (f > 1) f = 1; } float k = 1.33f*c-sqrtf(w); o[0] = 1.33f*e[0]+k*nx; o[1] = fabsf(1.33f*e[1]+k*ny); o[2] = 1.33f*e[2]+k*nz;
            }
            float s = o[0]*R->sun[0]+o[1]*R->sun[1]+o[2]*R->sun[2]; if (s > .9f && f > 0) { bright = (s-.9f)*10; bright = bright*bright*bright*(under ? 190 : 230)*(under ? f : 1); }
            int g = bright > 255 ? 255 : bright; d->c = g << 24 | g << 16 | (g*220 >> 8) << 8 | (int)(f*255); d->b[0] = .5f+.485f*o[0]; d->b[1] = .5f+.485f*o[2];
            float v[3]; for (int m = 0; m < 3; m++) v[m] = wview[m][0]*(x+nx*46)+wview[m][1]*y+wview[m][2]*(z+nz*46)+wview[m][3]; float w = v[2] < -8 ? -1/v[2] : .125f; d->a[0] = .5f+.5f*proj[0][0]*v[0]*w; d->a[1] = .5f-.5f*proj[1][1]*v[1]*w;
            if (still) { float X = d->a[0], Y = d->a[1]; d->b[0] = X+nx*.35f; d->b[1] = Y-nz*.5f-.004f; if (f > .9f) f = .9f; d->c = (d->c & ~255u) | (int)((.10f+.90f*f)*255); }
        }
    }
    use(SURFACE); blend(0); fog(1); GX_SetCullMode(GX_CULL_NONE); vertex_is(-1); GX_LoadPosMtxImm(wview, GX_PNMTX0); GX_LoadTexObj(&t_half, GX_TEXMAP0); GX_LoadTexObj(still ? &t_mirror : &pics[(int)R->heaven], GX_TEXMAP1); GX_LoadTexObj(&pics[H->fixed[6]], GX_TEXMAP3);
    float k[3] = { under ? .30f : .62f, under ? .62f : .86f, under ? .72f : .90f }; if (R->tint[0] > 0 && !under) memcpy(k, R->tint, 12); GXColor c = rgb(k, 1); GX_SetTevKColor(GX_KCOLOR1, c); f32 g[2][3] = { { .5f, 0, 0 }, { 0, .5f, 0 } }; GX_SetIndTexMatrix(GX_ITM_0, g, -3); GX_SetIndTexMatrix(GX_ITM_1, g, -4);
    Mtx m; memset(m, 0, sizeof m); m[0][0] = m[1][2] = 1/420.f; m[0][3] = fmodf(R->t*.06f, 1); m[1][3] = fmodf(R->t*.045f, 1); m[2][3] = 1; GX_LoadTexMtxImm(m, GX_TEXMTX1, GX_MTX2x4);
    for (int i = 0; i < RINGS; i++) { GX_Begin(GX_TRIANGLESTRIP, GX_VTXFMT1, (TURNS+1)*2); for (int j = 0; j <= TURNS; j++) for (int e = 0; e < 2; e++) { const Drop *d = &skin[i+e][j]; GX_Position3f32(d->p[0], d->p[1], d->p[2]); GX_Color1u32(d->c); GX_TexCoord2f32(d->a[0], d->a[1]); GX_TexCoord2f32(d->b[0], d->b[1]); } GX_End(); }
    corners_ += RINGS*(TURNS+1)*2; GX_SetCullMode(GX_CULL_FRONT); vertex_is(1);
}
/* ---- what is too many to be told one by one */
static inline float chance(u32 n) { n = n*747796405u+2891336453u; n = ((n >> ((n >> 28)+4)) ^ n)*277803737u; n = (n >> 22) ^ n; return (n >> 8)*(1/16777216.f); }
static void motes(const Motes *q, int box) {
    int n = q->many; if (n <= 0) return;
    use(PLAIN); blend(box ? 2 : 1); fog(box ? 2 : 1); vertex_is(0); GX_SetCullMode(GX_CULL_NONE); white(); GX_LoadPosMtxImm((void *)IDENTITY, GX_PNMTX0); flows(0); GX_LoadTexObj(&pics[(int)q->look], GX_TEXMAP0); int c = 0; static float o[2048][4]; float t = R->t;
    for (int i = 0; i < n && c < 2048; i++) {
        float a = chance(i*5+1), b = chance(i*5+2), d = chance(i*5+3), e = chance(i*5+4), p[3], w = q->size*(.4f+.9f*e*e), al = 1;
        if (box) { float L = q->wide; p[0] = a*L+q->at[0]*t+sn(t*.7f+i)*12; p[1] = b*L+q->at[1]*t; p[2] = d*L+q->at[2]*t; for (int k = 0; k < 3; k++) { float x = (p[k]-eye_[k])/L; x -= floorf(x); p[k] = eye_[k]+(x-.5f)*L; } }
        else { float u = a+t*q->speed*(.6f+.8f*e); u -= floorf(u); float g = b*6.2832f, r = sqrtf(d)*q->wide*(.35f+.65f*u); p[0] = q->at[0]+sn(g+1.5708f)*r+sn(t*3+i)*9; p[1] = q->at[1]+u*q->tall; p[2] = q->at[2]+sn(g)*r+sn(t*2.6f+i)*9; al = u < .06f ? u*16 : u > .9f ? (1-u)*10 : 1; if (R->sea > 0 && p[1] > R->level) continue; w *= .5f+u*.7f; }
        float v[3]; for (int m = 0; m < 3; m++) v[m] = wview[m][0]*p[0]+wview[m][1]*p[1]+wview[m][2]*p[2]+wview[m][3];
        if (v[2] > -30 || fabsf(v[0]) > -v[2]*.6f+w || fabsf(v[1]) > -v[2]*.46f+w) continue;
        o[c][0] = v[0]; o[c][1] = v[1]; o[c][2] = v[2]; o[c][3] = w; ((u32 *)(void *)&skin[0][0])[c] = (int)(q->c[0]) << 24 | (int)(q->c[1]) << 16 | (int)(q->c[2]) << 8 | (int)(q->c[3]*al); c++;
    }
    const u32 *C = (u32 *)(void *)&skin[0][0];
    if (c) { GX_Begin(GX_QUADS, GX_VTXFMT1, c*4); for (int i = 0; i < c; i++) { float *v = o[i], w = v[3]; for (int e = 0; e < 4; e++) { int r = e == 1 || e == 2, b = e > 1; GX_Position3f32(v[0]+(r ? w : -w), v[1]+(b ? -w : w), v[2]); GX_Color1u32(C[i]); GX_TexCoord2f32(r, b); } } GX_End(); }
    corners_ += c*4; vertex_is(1); GX_SetCullMode(GX_CULL_FRONT);
}
static void shoal(void) {           /* fish that go round together: each is six triangles, and turns its flash of silver to the sun */
    const float *q = R->shoal; int n = q[0]; if (n <= 0) return;
    use(PLAIN_BARE); blend(0); fog(1); vertex_is(0); GX_SetCullMode(GX_CULL_NONE); white(); GX_LoadPosMtxImm(wview, GX_PNMTX0); float t = R->t;
    for (int i = 0; i < n; i++) {
        float a = chance(i*7+1), b = chance(i*7+2)-.5f, c = chance(i*7+3)-.5f, g = a*6.2832f+t*q[6]*(.9f+.2f*c)+q[8], wob = sn(t*1.3f+a*20)*.25f, r = 1+(b+wob*.3f)*.42f; float cg = sn(g+1.5708f), sg = sn(g); float p[3] = { q[1]+cg*q[4]*r, q[2]+(c+wob*.4f)*q[5]+sn(g*2+t*.4f)*q[5]*.5f, q[3]+sg*q[4]*r*q[9] };
        float f[3] = { -sg, cg > 0 ? .08f : -.08f, cg*q[9] }, l = 1/sqrtf(f[0]*f[0]+f[1]*f[1]+f[2]*f[2]); if (q[6] < 0) l = -l; f[0] *= l; f[1] *= l; f[2] *= l; float w[3] = { -f[2], 0, f[0] }, z = q[7]*(.7f+.6f*a), v[3];
        for (int m = 0; m < 3; m++) v[m] = wview[m][0]*p[0]+wview[m][1]*p[1]+wview[m][2]*p[2]+wview[m][3];
        if (v[2] > -20 || fabsf(v[0]) > -v[2]*.6f+z*2 || fabsf(v[1]) > -v[2]*.46f+z*2) continue;
        float tail = sn(t*13+i*1.9f)*.45f, roll = sn(t*1.9f+a*14)*.7f, up[3] = { w[0]*roll, 1, w[2]*roll }; u32 col[2]; for (int e = 0; e < 2; e++) { float d = (w[0]*R->sun[0]+w[2]*R->sun[2])*(e ? -1 : 1)*.8f+.35f+roll*(e ? -.5f : .5f); d = d < .12f ? .12f : d > 1 ? 1 : d; d *= d; col[e] = (int)(70+185*d) << 24 | (int)(110+145*d) << 16 | (int)(140+115*d) << 8 | 255; }
        #define AT3(s, h, o) p[0]+f[0]*(s)*z+up[0]*(h)*z+w[0]*(o)*z, p[1]+f[1]*(s)*z+up[1]*(h)*z, p[2]+f[2]*(s)*z+up[2]*(h)*z+w[2]*(o)*z
        #define P3(s, h, o, c) GX_Position3f32(AT3(s, h, o)); GX_Color1u32(c); GX_TexCoord2f32(0, 0)
        GX_Begin(GX_TRIANGLES, GX_VTXFMT1, 18); for (int e = 0; e < 2; e++) { float s = e ? -.2f : .2f; u32 c1 = col[e], c0 = 0x3a6a92ff; P3(1, 0, 0, c1); P3(0, .42f, 0, c0); P3(0, 0, s, c1); P3(1, 0, 0, c1); P3(0, 0, s, c1); P3(0, -.36f, 0, 0xe8f4ffff); P3(0, .42f, 0, c0); P3(0, -.36f, 0, 0xe8f4ffff); P3(-1, 0, tail*.5f, c1); } GX_End();
        GX_Begin(GX_TRIANGLES, GX_VTXFMT1, 3); P3(-.85f, 0, tail*.4f, col[0]); P3(-1.5f, .36f, tail, 0xffd070ff); P3(-1.5f, -.36f, tail, 0xffd070ff); GX_End(); corners_ += 21;
    }
    vertex_is(1); GX_SetCullMode(GX_CULL_FRONT);
}
static void face(const float *p, float w, u32 c) {      /* a small square that looks at us */
    float v[3]; for (int m = 0; m < 3; m++) v[m] = view[m][0]*p[0]+view[m][1]*p[1]+view[m][2]*p[2]+view[m][3]; if (v[2] > -30 || fabsf(v[0]) > -v[2]*.6f+w || fabsf(v[1]) > -v[2]*.46f+w) v[2] = 1e4f;
    for (int e = 0; e < 4; e++) { int r = e == 1 || e == 2, b = e > 1; GX_Position3f32(v[0]+(r ? w : -w), v[1]+(b ? -w : w), v[2]); GX_Color1u32(c); GX_TexCoord2f32(r, b); }
}
static void lanterns(void) {        /* paper lanterns that rise together, each with its flame */
    int n = R->lan.many; if (n <= 0) return;
    static float at[700][4]; int c = 0; float t = R->lan.t;
    for (int i = 0; i < n && c < 700; i++) {
        float a = chance(i*9+1)*6.2832f, r = sqrtf(chance(i*9+2))*R->lan.wide, wait = chance(i*9+3), e = chance(i*9+4), u = t*(.6f+.8f*e)-wait*9; if (u < 0) continue;
        float *p = at[c], h = R->lan.tall*(1-1/(1+u*.10f)); p[0] = R->lan.at[0]+sn(a+1.5708f)*r+sn(R->t*.5f+i)*40+u*14; p[1] = R->lan.at[1]+h+sn(R->t*.9f+i*2.1f)*10; p[2] = R->lan.at[2]+sn(a)*r+sn(R->t*.4f+i*1.3f)*40; p[3] = R->lan.size*(.7f+.6f*e)*(u < 1 ? u : 1); c++;
    }
    if (!c) return;
    use(PLAIN_BARE); blend(0); fog(1); vertex_is(0); GX_SetCullMode(GX_CULL_NONE); white(); GX_LoadPosMtxImm(view, GX_PNMTX0);
    static const float C[7][2] = { { 1, 0 }, { .5f, .866f }, { -.5f, .866f }, { -1, 0 }, { -.5f, -.866f }, { .5f, -.866f }, { 1, 0 } };
    for (int i = 0; i < c; i++) {
        float *p = at[i], s = p[3], f = .82f+.18f*sn(R->t*9+i*2.3f); u32 lo = 0xffe08cff, mid = (int)(255*f) << 24 | (int)(150*f) << 16 | (int)(50*f) << 8 | 255, hi = (int)(200*f) << 24 | (int)(70*f) << 16 | (int)(34*f) << 8 | 255;
        for (int k = 0; k < 2; k++) { float y0 = p[1]+s*(k ? .5f : -1), y1 = p[1]+s*(k ? 1.35f : .5f), r0 = s*(k ? .95f : .62f), r1 = s*(k ? .55f : .95f); GX_Begin(GX_TRIANGLESTRIP, GX_VTXFMT1, 14); for (int e = 0; e < 7; e++) { GX_Position3f32(p[0]+C[e][0]*r0, y0, p[2]+C[e][1]*r0); GX_Color1u32(k ? mid : lo); GX_TexCoord2f32(0, 0); GX_Position3f32(p[0]+C[e][0]*r1, y1, p[2]+C[e][1]*r1); GX_Color1u32(k ? hi : mid); GX_TexCoord2f32(0, 0); } GX_End(); }
    }
    use(PLAIN); flows(0); blend(2); fog(0); GX_LoadPosMtxImm((void *)IDENTITY, GX_PNMTX0); GX_LoadTexObj(&pics[H->fixed[7]], GX_TEXMAP0); GX_Begin(GX_QUADS, GX_VTXFMT1, c*4); for (int i = 0; i < c; i++) face(at[i], at[i][3]*3.6f, 0xff8c3c58); GX_End();
    corners_ += c*32; vertex_is(1); GX_SetCullMode(pass == 3 ? GX_CULL_BACK : GX_CULL_FRONT);
}
#define SPARKS 180
static void bursts(void) {          /* fireworks: sparks that fly from one point, slow down, and fall */
    for (int b = 0; b < 6; b++) {
        float age = R->burst[b].age; if (age <= 0) continue;
        use(PLAIN); flows(0); blend(2); fog(0); vertex_is(0); GX_SetCullMode(GX_CULL_NONE); white(); GX_LoadPosMtxImm((void *)IDENTITY, GX_PNMTX0); GX_LoadTexObj(&pics[H->fixed[7]], GX_TEXMAP0); GX_Begin(GX_QUADS, GX_VTXFMT1, SPARKS*12);
        for (int i = 0; i < SPARKS; i++) {
            float y = 1-2*(i+.5f)/SPARKS, r = sqrtf(1-y*y), a = i*2.39996f, v = R->burst[b].size*(.8f+.3f*chance(i*3+b)), d[3] = { sn(a+1.5708f)*r, y, sn(a)*r };
            for (int e = 0; e < 3; e++) { float t = age-e*.055f; if (t < 0) t = 0; float k = 1-1/(1+t*2.6f), p[3]; for (int j = 0; j < 3; j++) p[j] = R->burst[b].at[j]+d[j]*v*k; p[1] -= 90*t*t; float l = 1.25f-age*.55f; if (l > 1) l = 1; if (age > 1 && chance(i*7+(int)(R->t*24)) > .55f) l *= .3f; if (l < 0) l = 0; l *= 1-e*.3f; const float *c = R->burst[b].c; face(p, R->burst[b].size*.017f*(1-e*.22f), (int)(c[0]*l) << 24 | (int)(c[1]*l) << 16 | (int)(c[2]*l) << 8 | 255); }
        }
        GX_End(); corners_ += SPARKS*12; vertex_is(1); GX_SetCullMode(pass == 3 ? GX_CULL_BACK : GX_CULL_FRONT);
    }
}
static void overlay(void) {
    flat(); shader = NONE; use(PLAIN); flows(0); white();
    if (R->bloom > 0) { GX_LoadTexObj(&t_glow[0], GX_TEXMAP0); blend(2); GX_SetZMode(GX_FALSE, GX_ALWAYS, GX_FALSE); int k = R->bloom*255; if (k > 255) k = 255; sheet(0, 0, 640, 480, k << 24 | k << 16 | k << 8 | 255, 0, 0, 1, 1); }
    if (R->word > 0) { flows(0); GX_LoadTexObj(&pics[W[(int)R->word-1]], GX_TEXMAP0); blend(1); GX_SetZMode(GX_FALSE, GX_ALWAYS, GX_FALSE); sheet(64, 392, 576, 456, ~0, 0, 0, 1, 1); }
    if (R->over[3] > 0) { use(PLAIN_BARE); blend(1); GX_SetZMode(GX_FALSE, GX_ALWAYS, GX_FALSE); GXColor c = rgb(R->over, 1/255.f); sheet(0, 0, 640, 480, c.r << 24 | c.g << 16 | c.b << 8 | (int)R->over[3], 0, 0, 1, 1); }
}
static void shelf(const Head *h, GXTexObj *o) {
    const Pic *P = AT(h->pic_at);
    for (u32 i = 0; i < h->pics; i++) { int w = P[i].fmt & 256 ? GX_CLAMP : GX_REPEAT; GX_InitTexObj(&o[i], AT(P[i].at), P[i].w, P[i].h, P[i].fmt & 255, w, w, P[i].mips > 1); if (P[i].mips > 1) GX_InitTexObjLOD(&o[i], GX_LIN_MIP_LIN, GX_LINEAR, 0, P[i].mips-1, -.3f, GX_FALSE, GX_FALSE, GX_ANISO_1); }
}
static void enter(int s) { own = pack[s & 1]; const Head *h = (const Head *)own; S1 = AT(h->solid_at); W = AT(h->word_at); shelf(h, pics+G->pics); }
static void paint(int n) {
    static int here = -1; R = row_of(n); I = (const Item *)(R+1); int sc = scene_of(n); if (sc != here) enter(sc), here = sc;
    flows_ = -1; room_at = 0; side ^= 1; memset(done, 0, sizeof done); corners_ = 0; shader = NONE; blend_ = fog_ = -1; memcpy(eye_, R->eye, 12); song_muffle = R->muffle;
    GX_InvVtxCache(); GX_InvalidateTexAll(); GXColor fc = rgb(R->fogc, 1), day = { 176, 158, 128, 255 }; GX_SetCopyClear(R->probe_on ? day : fc, GX_MAX_Z24);          /* what comes in from outside is only light, for the gold */
    for (int i = 0; i < 3; i++) { for (int j = 0; j < 3; j++) wview[i][j] = R->R[i*3+j]; wview[i][3] = -(R->R[i*3]*eye_[0]+R->R[i*3+1]*eye_[1]+R->R[i*3+2]*eye_[2]); }
    float sy = R->sun[1] > .2f ? R->sun[1] : .2f; memset(causm, 0, sizeof causm);        /* the light's net lies along the sun's rays */
    for (int i = 0; i < 2; i++) { float k = (i ? 1/610.f : 1/470.f)*R->netk, *u = causm[i][0], *v = causm[i][1]; u[0] = k; u[1] = -k*R->sun[0]/sy; v[2] = k; v[1] = -k*R->sun[2]/sy; if (i) { u[2] = .3f*k; v[0] = -.3f*k; } causm[i][2][3] = 1; u[3] = fmodf(R->t*(i ? -.050f : .043f), 1); v[3] = fmodf(R->t*(i ? .037f : .031f), 1); }
    glow(); GX_LoadTexObj(&t_shadow, GX_TEXMAP2); GX_LoadTexObj(&t_ramp, GX_TEXMAP3); shade(); GX_SetColorUpdate(GX_TRUE); GX_LoadTexObj(&t_shadow, GX_TEXMAP2); GX_LoadTexObj(&t_ramp, GX_TEXMAP3); blend_ = -1; mirror(); GX_SetCopyClear(fc, GX_MAX_Z24); doubled();
    memcpy(view, wview, sizeof view); GX_LoadProjectionMtx(proj, GX_PERSPECTIVE); window(640, 480); vertex_is(1); GX_SetCullMode(GX_CULL_FRONT); shader = NONE; fog_ = blend_ = -1; pass = 2; lamps();
    int i = 0; for (; i < (int)R->many && !(I[i].flags & 4); i++) if (!(I[i].flags & UNSEEN)) { item_no = i; draw(&I[i]); }
    shoal(); copy(b_half, 320, 240, GX_TF_RGB565, 1); blend_ = -1; if (R->edge > -9e4f) { if (eye_[2] > R->edge || eye_[1] > R->level) surface(R->level, R->edge, 1e6f); surface(R->level2, -1e6f, R->edge); } else surface(R->level, -1e6f, 1e6f); GX_LoadTexObj(&t_ramp, GX_TEXMAP3); lanterns();
    motes(&R->a, 0);
    for (; i < (int)R->many; i++) if (!(I[i].flags & UNSEEN)) { item_no = i; draw(&I[i]); }
    bursts(); motes(&R->b, 1); copy(b_half, 320, 240, GX_TF_RGB565, 1); blend_ = -1; overlay();
}
static volatile u32 beats; static void beat(u32 c) { beats++; }
int main(void) {
    VIDEO_Init(); GXRModeObj *mode = &TVNtsc480Prog; for (int i = 0; i < 2; i++) xfb[i] = MEM_K0_TO_K1(SYS_AllocateFramebuffer(mode)); VIDEO_Configure(mode); VIDEO_ClearFrameBuffer(mode, xfb[0], COLOR_BLACK); VIDEO_SetNextFramebuffer(xfb[0]); VIDEO_SetBlack(FALSE); VIDEO_SetPreRetraceCallback(beat); VIDEO_Flush(); VIDEO_WaitVSync();
    fifo = memalign(32, 512*1024); memset(fifo, 0, 512*1024); GX_Init(fifo, 512*1024); GX_SetPixelFmt(GX_PF_RGB8_Z24, GX_ZC_LINEAR); GX_SetCopyFilter(GX_FALSE, 0, GX_FALSE, 0); GX_SetDispCopySrc(0, 0, 640, 480); GX_SetDispCopyDst(640, 480); GX_SetDispCopyYScale(1); GX_SetDispCopyGamma(GX_GM_1_0); GX_SetFieldMode(GX_FALSE, GX_FALSE);
    disc_start(); G = H = (const Head *)shared; S0 = AT(H->solid_at); for (int i = 0; i < 1024; i++) table[i] = sinf(i*6.2831853f/1024);
    pics = memalign(32, 400*sizeof *pics); shelf(H, pics);
    b_half = memalign(32, 320*240*2); b_mirror = memalign(32, 320*240*2); DCInvalidateRange(b_mirror, 320*240*2); GX_InitTexObj(&t_mirror, b_mirror, 320, 240, GX_TF_RGB565, GX_CLAMP, GX_CLAMP, GX_FALSE); b_shadow = memalign(32, 512*512); b_probe = memalign(32, 128*128*2); for (int i = 0; i < 2; i++) b_glow[i] = memalign(32, 160*120*2), room[i] = memalign(32, ROOM), memset(b_glow[i], 0, 160*120*2), DCFlushRange(b_glow[i], 160*120*2);
    memset(b_half, 0, 320*240*2); DCFlushRange(b_half, 320*240*2); DCInvalidateRange(b_shadow, 512*512); DCInvalidateRange(b_probe, 128*128*2);
    GX_InitTexObj(&t_half, b_half, 320, 240, GX_TF_RGB565, GX_CLAMP, GX_CLAMP, GX_FALSE); GX_InitTexObj(&t_shadow, b_shadow, 512, 512, GX_TF_I8, GX_CLAMP, GX_CLAMP, GX_FALSE); GX_InitTexObj(&t_probe, b_probe, 128, 128, GX_TF_RGB565, GX_CLAMP, GX_CLAMP, GX_FALSE); for (int i = 0; i < 2; i++) GX_InitTexObj(&t_glow[i], b_glow[i], 160, 120, GX_TF_RGB565, GX_CLAMP, GX_CLAMP, GX_FALSE);
    for (int i = 0; i < 256; i++) for (int y = 0; y < 4; y++) ramp[(i/8)*32+y*8+i%8] = i; DCFlushRange(ramp, sizeof ramp); GX_InitTexObj(&t_ramp, ramp, 256, 4, GX_TF_I8, GX_CLAMP, GX_CLAMP, GX_FALSE);
    GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_POS, GX_POS_XYZ, GX_F32, 0); GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_NRM, GX_NRM_XYZ, GX_F32, 0); GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_CLR0, GX_CLR_RGBA, GX_RGBA8, 0); GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_CLR1, GX_CLR_RGBA, GX_RGBA8, 0); GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_TEX0, GX_TEX_ST, GX_F32, 0);
    GX_SetVtxAttrFmt(GX_VTXFMT1, GX_VA_POS, GX_POS_XYZ, GX_F32, 0); GX_SetVtxAttrFmt(GX_VTXFMT1, GX_VA_CLR0, GX_CLR_RGBA, GX_RGBA8, 0); GX_SetVtxAttrFmt(GX_VTXFMT1, GX_VA_TEX0, GX_TEX_ST, GX_F32, 0); GX_SetVtxAttrFmt(GX_VTXFMT1, GX_VA_TEX1, GX_TEX_ST, GX_F32, 0);
    guPerspective(proj, 46.4f, 4/3.f, 12, 26000); for (int i = 0; i < 40; i++) { row_of(0); disc_goes_on(0); VIDEO_WaitVSync(); } talk.free = mallinfo().fordblks+(u32)SYS_GetArenaHi()-(u32)SYS_GetArenaLo(); disc_waits = 0; song_start(); talk.pictures = list->rows; int fb = 1, was = 0, fresh = 1; u32 first = beats, n = 0; song_go = 1;
    for (;;) {
        u32 ask = talk.ask;
        if (ask) { song_go = 3; n = ask-1; if (n >= list->rows) n = list->rows-1; was = 1; if (talk.now == ask) { VIDEO_WaitVSync(); continue; } }
        else { if (was) { was = 0; fresh = 1; } n = beats-first; if ((s32)n < 0) n = 0; if (fresh) { fresh = 0; row_of(0); for (int i = 0; i < 60; i++) { disc_goes_on(0); usleep(8000); } first = beats+1; song_go = 1; n = 0; } song_want = n; if (n >= list->rows) { n = list->rows-1; talk.now = list->rows+1; VIDEO_WaitVSync(); song_go = 3; continue; } }
        u64 t0 = gettime(); paint(n); GX_Flush(); talk.busy = ticks_to_microsecs(gettime()-t0); if (talk.busy > talk.heavy) talk.heavy = talk.busy; talk.corners = corners_; talk.song = song_busy; talk.waits = disc_waits; if (room_at > talk.room) talk.room = room_at;
        blend(0); GX_SetColorUpdate(GX_TRUE); GX_SetZMode(GX_TRUE, GX_LEQUAL, GX_TRUE); GX_CopyDisp(xfb[fb], GX_TRUE); GX_DrawDone(); disc_goes_on(n); talk.gpu = ticks_to_microsecs(gettime()-t0);
        VIDEO_SetNextFramebuffer(xfb[fb]); VIDEO_Flush(); talk.fb = (u32)xfb[fb]; if (!ask) { u32 d = beats-first-n; if ((s32)d > 0) talk.late += d; while ((s32)(beats-first-n) < 1) { disc_goes_on(n); VIDEO_WaitVSync(); } } else { VIDEO_WaitVSync(); VIDEO_WaitVSync(); }
        fb ^= 1; talk.now = n+1;
    }
}
