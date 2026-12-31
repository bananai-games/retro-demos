/* The Xbox's demo: sixty times a second it reads the director's row and paints it: the map of the shadows, the street's mirror,
   the picture itself, what glows. What the rows and the solids look like is written by gen/data.py. */
#include "xbox.h"
#include "../build/vp.h"
enum { LIT = 1, ADD = 4, NOFOG = 32, CLAMP = 256, WET = 8192, GLASS = 4096, CHROME = 32768, CARVED = 65536 };
enum { SOFT = 2, LAST = 4, CASTS = 8, UNSEEN = 16, DOUBLED = 256 };
typedef struct { float r; u32 parts, at, pad; } Solid;
typedef struct { u32 kind; s32 pic; u32 corners, a, b, list, many, pose, soft, along; } Part;
typedef struct { u32 w, h, fmt, at; } Pic;
typedef struct { float x, y, z; u16 solid, flags; u32 color; s16 m[9]; u16 size; s16 curl, phase; u16 k, pad; } Item;
typedef struct { float eye[3], R[9], sun[3], key[3], up[3], down[3], lamp[4][8], fogc[3], fog0, fog1, look[3], wide, t, rain, wet, gloss, bloom, over[4], muffle, word, worda, mode, torch[3], reach, lens, ground, tile, bump, sky, skyv[4], web, webv[4], confetti, pane, spare[3]; u32 many; } Row;
typedef struct { u32 magic, solids, solid_at, pics, pic_at, words, word_at, song, fixed[8]; } Head;
typedef struct { u32 at, size, rows_at, block, row, pad[3]; } Scene;
typedef struct { u32 magic, rows, scenes, shared_at, shared, blocks, pad[2]; Scene scene[7]; u32 row_at[]; } Disc;
enum { F_WHITE, F_CUBE, F_RIPPLE, F_DROP, RIPPLES = 16 };
enum { GLOSS, WEB = 2, TORCH };
/* where things are in the memory */
#define PUSH 0x02d00000
#define HALF 0x00180000
#define FB0 0x00700000
#define FB1 0x00840000
#define ZETA 0x00980000
#define SMALL 0x00ac0000
#define SMALLZ 0x00b20000
#define GLOW0 0x00b80000
#define GLOW1 0x00ba0000
#define DEEP 0x00c00000
#define COPY 0x01000000
#define INDEX 0x01130000
#define SHARED 0x01140000
#define OWN 0x02100000
#define EACH 0x00600000
#define ROWS 0x03000000
#define BLOCK 0x00020000
#define BLOCKS 96
#define SHOT 0x03c00000
#define SOUND 0x03e00000
#define DEEPW 1024
/* what is told to who looks from outside; it asks for a picture with `ask`: that one, and the next only when it is asked for */
struct { u32 sign[4], ask, now, pictures, late, busy, corners, song, shot, step, heavy, state, chip; } volatile talk __attribute__((aligned(32))) = { { 0x41584f47, 0x43544c4b, 0x5a17c0de, 0x9abcdef3 } };
static volatile u32 flag __attribute__((aligned(16)));
#define D ((const Disc *)INDEX)
#define H ((const Head *)SHARED)
static u32 *P; static const Head *mine; static u32 own; static const Item *I; static u32 corners;
/* what is in the drawers: bit 31 says the shared one, otherwise that of the scene that is on */
static inline u32 where(u32 o) { return o >> 31 ? SHARED+(o & 0x7fffffff) : own+o; }
#define AT(o) ((void *)where(o))
static inline const Solid *solid(u32 i) { return i < H->solids ? (const Solid *)AT(H->solid_at)+i : (const Solid *)AT(mine->solid_at)+(i-H->solids); }
static inline const Pic *pic(u32 i) { return i < H->pics ? (const Pic *)AT(H->pic_at)+i : (const Pic *)AT(mine->pic_at)+(i-H->pics); }
/* ---- the chip's queue of orders ---- */
static inline void to(u32 m, u32 n) { *P++ = n << 18 | m; }
static inline void set(u32 m, u32 v) { to(m, 1); *P++ = v; }
static inline u32 bits(float f) { union { float f; u32 u; } q = { f }; return q.u; }
static inline void setf(u32 m, float v) { set(m, bits(v)); }
static void constants(u32 at, const float *v, u32 fours) { set(0x1ea4, at); while (fours) { u32 n = fours < 8 ? fours : 8; to(0xb80, n*4); for (u32 i = 0; i < n*4; i++) *P++ = bits(*v++); fours -= n; } }
static inline void constant(u32 at, float x, float y, float z, float w) { set(0x1ea4, at); to(0xb80, 4); *P++ = bits(x); *P++ = bits(y); *P++ = bits(z); *P++ = bits(w); }
static int program = -1;
static void use(int k) { if (k == program) return; program = k; set(0x1e9c, 0); const u32 *v = vp[vp_at[k]]; u32 n = (vp_at[k+1]-vp_at[k])*4; while (n) { u32 q = n < 32 ? n : 32; to(0xb00, q); for (u32 i = 0; i < q; i++) *P++ = *v++; n -= q; } set(0x1ea0, 0); }
static void pci(int b, int d, int r, u32 v) { out32(0xcf8, 0x80000000 | b << 16 | d << 11 | r); out32(0xcfc, v); }
static void idx(u32 at, u8 i, u8 v) { R8(0xfd000000+at) = i; R8(0xfd000001+at) = v; }
static void chip(void) {
    pci(0, 30, 0x18, 0x00010100); pci(0, 30, 0x20, 0xfdf0fd00); pci(0, 30, 0x24, 0xf7f0f000); pci(0, 30, 4, 7); pci(0, 9, 0x20, 0xff61); pci(0, 9, 4, 5); pci(1, 0, 0x10, 0xfd000000); pci(1, 0, 0x14, 0xf0000000); pci(1, 0, 4, 7); pci(0, 6, 0x18, 0xfec00000); pci(0, 6, 4, 7); pci(0, 9, 4, 5);
    NV(0x200) = ~0u; NV(0x140) = 0; NV(0x680600) = 0x80100030; NV(0x600800) = FB0;
    R8(0xfd0c03c2) = 0xe3; idx(0xc03c4, 1, 1); idx(0xc03c4, 4, 6); idx(0xc03c4, 2, 15); idx(0xc03c4, 0, 3); idx(0x6013d4, 0x1f, 0x57); idx(0x6013d4, 0x11, 0); int w = 640, h = 480, p = 640*4/8;
    idx(0x6013d4, 0x01, w/8-1); idx(0x6013d4, 0x12, (h-1) & 255); idx(0x6013d4, 0x07, ((h-1) >> 8 & 1) << 1 | ((h-1) >> 9 & 1) << 6 | 16); idx(0x6013d4, 0x09, 0x40); idx(0x6013d4, 0x18, 0xff); idx(0x6013d4, 0x25, 0); idx(0x6013d4, 0x13, p & 255); idx(0x6013d4, 0x19, (p >> 8 & 7) << 5); idx(0x6013d4, 0x28, 0x83); idx(0x6013d4, 0x17, 0xe3); idx(0x6013d4, 0x0c, 0); idx(0x6013d4, 0x0d, 0);
    (void)R8(0xfd6013da); R8(0xfd6013c0) = 0x10; R8(0xfd6013c0) = 1; R8(0xfd6013c0) = 0x20; idx(0xc03ce, 5, 0x40); idx(0xc03ce, 6, 5);
    /* the chip's own memory: a table of names, the engine for solids, and "all of the memory" */
    volatile u32 *M = (u32 *)0xfd700000; for (int i = 0; i < 0x4000; i++) M[i] = 0; u32 all = 0x1100, solids = 0x1200;
    M[all/4] = 0x0002b03d; M[all/4+1] = 0x03ffffff; M[all/4+2] = 3; M[all/4+3] = 3; M[solids/4] = 0x97;
    u32 name[2] = { 1, 2 }, what[2] = { solids, all }; for (int i = 0; i < 2; i++) { u32 k = 0, q = name[i]; while (q) { k ^= q & 511; q >>= 9; } M[k*2] = name[i]; M[k*2+1] = 0x80010000 | what[i] >> 4; }
    NV(0x3200) = 0; NV(0x3250) = 0; NV(0x3220) = 0; NV(0x2210) = 0x03000000; NV(0x2504) = 1; NV(0x3204) = 0x100; NV(0x3228) = 0; NV(0x322c) = all >> 4; NV(0x3240) = NV(0x3244) = PUSH; NV(0x3254) = 1; NV(0x2500) = 1; NV(0x2140) = 0;
    NV(0x400140) = 0; NV(0x400144) = 0x10010100; NV(0x400148) = 0; NV(0x400720) = 1; NV(0x3250) = 1; NV(0x3200) = 1; NV(0x3220) = 1;
    P = (u32 *)PUSH; to(0, 1); *P++ = 1; static const u16 A[] = { 0x180, 0x184, 0x188, 0x190, 0x194, 0x198, 0x19c, 0x1a0, 0x1a4, 0x1a8 }; for (int i = 0; i < 10; i++) set(A[i], 2);
    static const u32 F[][2] = { { 0x290, 0x1 }, { 0x2b4, 0 }, { 0x300, 0 }, { 0x310, 0 }, { 0x314, 0 }, { 0x318, 0 }, { 0x328, 0 }, { 0x32c, 0 }, { 0x330, 0 }, { 0x334, 0 }, { 0x338, 0 }, { 0x37c, 0x1d01 }, { 0x38c, 0x1b02 }, { 0x390, 0x1b02 }, { 0x3a0, 0x901 }, { 0x3b8, 1 }, { 0x294, 0x20001 }, { 0x420, 0 }, { 0x424, 0 }, { 0x428, 0 }, { 0x42c, 0 }, { 0x2a4, 1 }, { 0x2a0, 6 }, { 0x29c, 0x2601 }, { 0x17bc, 0 }, { 0x17c4, 0 }, { 0x1d78, 0x10 }, { 0x1d7c, 0xffff0000 }, { 0x1e68, 0x7f800000 }, { 0x1e6c, 6 }, { 0x1e94, 6 }, { 0x1e98, 0 }, { 0x1e78, 0x210000 }, { 0x1e74, 0 }, { 0x17f8, 0 }, { 0x9fc, 0 }, { 0x43c, 8 }, { 0x354, 0x203 }, { 0x350, 0x8006 }, { 0x3a4, 0 } };
    for (u32 i = 0; i < sizeof F/8; i++) set(F[i][0], F[i][1]);
    setf(0x9c0, 1); setf(0x9c4, 1); setf(0x9c8, 0); setf(0x394, 0); setf(0x398, 16777215); for (int i = 0; i < 4; i++) setf(0xa20+i*4, 0), setf(0xaf0+i*4, 0); for (int i = 0; i < 16; i++) set(0x1760+i*4, 2);
}
static void kick(void) { __asm__ volatile("sfence; lock; addl $0,(%%esp)" ::: "memory"); NV(0x800040) = (u32)P; }
/* ---- where it paints, with what, how ---- */
static float sw, sh;
static void target(u32 at, u32 deep, int w, int h, int pitch, int zp) { set(0x110, 0); to(0x200, 5); *P++ = w << 16; *P++ = h << 16; *P++ = 0x128; *P++ = zp << 16 | pitch; *P++ = at; set(0x214, deep); set(0x2c0, (w-1) << 16); set(0x2e0, (h-1) << 16); set(0x1d98, (w-1) << 16); set(0x1d9c, (h-1) << 16); sw = w; sh = h; }
static void clear(u32 what, u32 c) { set(0x1d8c, 0xffffff00); set(0x1d90, c); set(0x1d94, what); }
static void unit(int i, u32 at, u32 fmt, u32 how, u32 filter, u32 pitch, u32 rect) { u32 b = 0x1b00+i*64; to(b, 6); *P++ = at; *P++ = fmt | 0x9; *P++ = how; *P++ = 0x4003ffc0; *P++ = pitch << 16; *P++ = filter | 0x2000; set(b+0x1c, rect); }
static void off(int i) { set(0x1b0c+i*64, 0); }
static int bound[4];
static void picture(int i, int k) { if (bound[i] == k) return; bound[i] = k; const Pic *p = pic(k); unit(i, where(p->at), p->fmt & ~1u, p->fmt & 1 ? 0x30303 : 0x10101, (p->fmt >> 16 & 15) > 1 ? 0x02060000 : 0x02020000, 0, 0); }
static void plain(int i, u32 at, int w, int h, int pitch) { bound[i] = -1; unit(i, at, 0x11220, 0x30303, 0x02020000, pitch, w << 16 | h); }
/* the combiners: Z zero, O one, X 2x-1, A the alpha of a register */
enum { Z = 0, O = 0x20, X = 0x40, A = 0x10, C0 = 1, C1 = 2, FOG = 3, V0 = 4, V1 = 5, T0 = 8, T1, T2, T3, R0, R1 };
#define IN(a, b, c, d) ((a) << 24 | (b) << 16 | (c) << 8 | (d))
#define OUT(ab, cd, sum, how) ((how) << 12 | (sum) << 8 | (ab) << 4 | (cd))
#define DUP OUT(0, 0, 0, 0)
typedef struct { u32 c, co, a, ao; } Stage;
static void mix(const Stage *q, int n, u32 tex, u32 cw0, u32 cw1) { to(0xac0, n); for (int i = 0; i < n; i++) *P++ = q[i].c; to(0x1e40, n); for (int i = 0; i < n; i++) *P++ = q[i].co; to(0x260, n); for (int i = 0; i < n; i++) *P++ = q[i].a; to(0xaa0, n); for (int i = 0; i < n; i++) *P++ = q[i].ao; set(0x1e60, n | 0x11100); set(0x1e70, tex); to(0x288, 2); *P++ = cw0; *P++ = cw1; }
#define FOGGED IN(FOG | A, R0, FOG, Z)
#define BARE IN(Z, Z, Z, R0)
#define ALPHA IN(Z, Z, R0 | A, 0x80)
static u32 rgb(const float *c, float k) { u32 o = 0xff000000; for (int i = 0; i < 3; i++) { float v = c[i]*k; v = v < 0 ? 0 : v > 1 ? 1 : v; o |= (u32)(v*255+.5f) << (16-8*i); } return o; }
static u32 side(const float *v) { u32 o = 0xff000000; for (int i = 0; i < 3; i++) o |= (u32)(v[i]*127.5f+127.5f) << (16-8*i); return o; }
/* light on each point of the picture: how it looks at the great light, what the map of the shadows says, and what shines */
static void skin_mix(const Row *r) {
    static const Stage q[] = {
        { IN(T1 | X, C0 | X, T1 | X, T2 | X), OUT(R1, R0, 0, 0x80 | 0x40 | 3), 0, 0 },
        { IN(T3, R1 | A, T0, V0), OUT(R1, T0, 0, 0), IN(R0 | A, R0 | A, Z, Z), OUT(R0, 0, 0, 0) },
        { IN(R1, C0, Z, Z), OUT(R1, 0, 0, 0), IN(R0 | A, R0 | A, Z, Z), OUT(R0, 0, 0, 0) },
        { IN(R1, Z | O, V1, Z | O), OUT(0, 0, R1, 0x10), IN(R0 | A, R0 | A, Z, Z), OUT(R0, 0, 0, 0) },
        { IN(R1, T0, Z, Z), OUT(R0, 0, 0, 0), IN(R0 | A, R0 | A, Z, Z), OUT(R0, 0, 0, 0) },
        { IN(R0, Z | O, V1 | A, C1), OUT(0, 0, R0, 0), IN(R0 | A, T3 | A, Z, Z), OUT(R0, 0, 0, 0) },
        { IN(R0, Z | O, R0 | A, C0), OUT(0, 0, R0, 0), IN(V0 | A, Z | O, Z, Z), OUT(R0, 0, 0, 0) } };
    mix(q, 7, 1 | 3 << 5 | 3 << 10 | 2 << 15, FOGGED, ALPHA); set(0xa60, side(r->sun)); set(0xa60+8, rgb(r->key, .5f)); set(0xa80+20, rgb(r->up, .55f));
}
/* a car's body: the sky of the city slides in it */
static void chrome_mix(const Row *r) {
    static const Stage q[] = {
        { IN(T1 | X, C0 | X, Z, Z), OUT(R1, 0, 0, 0x80 | 2), 0, 0 }, { IN(T3, R1 | A, T0, V0), OUT(R1, T0, 0, 0), 0, 0 }, { IN(R1, C0, Z, Z), OUT(R1, 0, 0, 0), 0, 0 }, { IN(R1, Z | O, V1, Z | O), OUT(0, 0, R1, 0x10), 0, 0 },
        { IN(R1, T0, T2, V1 | A), OUT(R0, R1, 0, 0), 0, 0 }, { IN(R0, Z | O, R1, C0), OUT(0, 0, R0, 0), 0, 0 }, { IN(R0, Z | O, T2, C1), OUT(0, 0, R0, 0), IN(V0 | A, Z | O, Z, Z), OUT(R0, 0, 0, 0) } };
    mix(q, 7, 1 | 3 << 5 | 1 << 10 | 2 << 15, FOGGED, ALPHA); set(0xa60, side(r->sun)); set(0xa60+8, rgb(r->key, .5f)); set(0xa60+20, 0xffffffff); set(0xa80+24, 0xff707070);
}
/* light that has come through moving water */
static void web_mix(const Row *r) {
    static const Stage q[] = {
        { IN(T1 | X, C0 | X, Z, Z), OUT(R1, 0, 0, 0x80 | 2), 0, 0 }, { IN(T3, R1 | A, T0, V0), OUT(R1, T0, 0, 0), 0, 0 }, { IN(R1, C0, Z, Z), OUT(R1, 0, 0, 0x10), 0, 0 }, { IN(R1, T2, V1, Z | O), OUT(0, 0, R1, 0x10), 0, 0 },
        { IN(R1, T0, Z, Z), OUT(R0, 0, 0, 0), 0, 0 }, { IN(R0, Z | O, V1 | A, C1), OUT(0, 0, R0, 0), IN(V0 | A, Z | O, Z, Z), OUT(R0, 0, 0, 0) } };
    mix(q, 6, 1 | 3 << 5 | 1 << 10 | 2 << 15, FOGGED, ALPHA); set(0xa60, side(r->sun)); set(0xa60+8, rgb(r->key, .5f)); set(0xa80+20, rgb(r->up, .55f));
}
/* the great light is at a place, and gets weaker */
static void torch_mix(const Row *r) {
    static const Stage q[] = {
        { IN(T1 | X, T2 | X, Z, Z), OUT(R1, 0, 0, 0x80 | 2), 0, 0 }, { IN(T3, R1 | A, T0, V0), OUT(R1, T0, 0, 0), 0, 0 }, { IN(R1, V1 | A, Z, Z), OUT(R1, 0, 0, 0), 0, 0 }, { IN(R1, C0, V1, Z | O), OUT(0, 0, R1, 0x10), 0, 0 },
        { IN(R1, T0, Z, Z), OUT(R0, 0, 0, 0), IN(V0 | A, Z | O, Z, Z), OUT(R0, 0, 0, 0) } };
    mix(q, 5, 1 | 3 << 5 | 3 << 10 | 2 << 15, FOGGED, ALPHA); set(0xa60+12, rgb(r->key, .5f));
}
/* metal: the picture says which way each point of it looks */
static void carved_mix(const Row *r) {
    static const Stage q[] = {
        { IN(T0 | X, T1 | X, T0 | X, T2 | X), OUT(R1, R0, 0, 0x80 | 0x40 | 3), 0, 0 }, { IN(T3, R1 | A, V0, T0 | A), OUT(R1, T0, 0, 0), IN(R0 | A, R0 | A, Z, Z), OUT(R0, 0, 0, 0) }, { IN(R1, C0, Z, Z), OUT(R1, 0, 0, 0), IN(R0 | A, R0 | A, Z, Z), OUT(R0, 0, 0, 0) },
        { IN(R1, V1 | A, V1, Z | O), OUT(0, 0, R1, 0x10), IN(R0 | A, R0 | A, Z, Z), OUT(R0, 0, 0, 0) }, { IN(R1, T0, Z, Z), OUT(R0, 0, 0, 0), IN(R0 | A, T3 | A, Z, Z), OUT(R0, 0, 0, 0) },
        { IN(R0 | A, C0, T0, Z | O), OUT(R1, 0, 0, 0), 0, 0 }, { IN(R0, Z | O, R1, V1 | A), OUT(0, 0, R0, 0), IN(V0 | A, Z | O, Z, Z), OUT(R0, 0, 0, 0) } };
    mix(q, 7, 1 | 3 << 5 | 3 << 10 | 2 << 15, FOGGED, ALPHA); set(0xa60+8, rgb(r->key, .5f)); set(0xa60+20, rgb(r->key, .7f));
}
/* glass: what is behind it, bent, and the sky in it */
static void pane_mix(const Row *r) {
    static const Stage q[] = { { IN(T1, V0, T2, V1 | A), OUT(0, 0, R0, 0), 0, 0 }, { IN(R0, Z | O, T2, C0), OUT(0, 0, R0, 0), IN(V0 | A, Z | O, Z, Z), OUT(R0, 0, 0, 0) } };
    mix(q, 2, 1 | 6 << 5 | 1 << 10, FOGGED, ALPHA); set(0xa60+4, 0xff181818); to(0x1b68, 4); *P++ = bits(r->pane); *P++ = 0; *P++ = 0; *P++ = bits(r->pane);
}
static void plain_mix(int fog) { static const Stage q = { IN(T0, V0, Z, Z), OUT(R0, 0, 0, 0), IN(T0 | A, V0 | A, Z, Z), OUT(R0, 0, 0, 0) }; mix(&q, 1, 1, fog ? FOGGED : BARE, ALPHA); }
static void blend(int k) { set(0x304, k > 0); if (k) { set(0x344, 0x302); set(0x348, k == 2 ? 1 : 0x303); } set(0x35c, k == 0); }
static float V[4][4]; static const Row *now_; static int mirrored;
/* from the world to the picture, in points; what is near fills the depth */
static void view(const Row *r, float w, float h, int flip) {
    const float *m = r->R, *e = r->eye, f = w*.875f, n = 8, far = 24000; float q[4][4]; mirrored = flip; now_ = r;
    float d[3]; for (int i = 0; i < 3; i++) d[i] = -(m[i*3]*e[0]+m[i*3+1]*e[1]+m[i*3+2]*e[2]);
    for (int k = 0; k < 4; k++) { float x = k < 3 ? m[k] : d[0], y = k < 3 ? m[3+k] : d[1], z = -(k < 3 ? m[6+k] : d[2]), one = k == 3; q[0][k] = x*f+z*w/2; q[1][k] = -y*f+z*h/2; q[2][k] = (z*far/(far-n)-one*far*n/(far-n))*16777215.f; q[3][k] = z; }
    memcpy(V, q, sizeof q); if (flip) for (int i = 0; i < 4; i++) q[i][1] = -q[i][1]; constants(4, &q[0][0], 4);
    float len = 1/(r->fog1-r->fog0); constant(8, e[0], flip ? -e[1] : e[1], e[2], 1); constant(9, r->sun[0], r->sun[1], r->sun[2], 0); constant(24, 0, .5f, 1, 2); constant(26, r->fog0, len, 1, .0f); constant(11, r->down[0], r->down[1], r->down[2], 0); constant(12, r->up[0], r->up[1], r->up[2], 0); constant(27, 0, 0, 32, 0);
    for (int i = 0; i < 4; i++) { const float *l = r->lamp[i]; constant(13+i*2, l[0], l[1], l[2], 1/(l[3]*l[3]+1)); constant(14+i*2, l[4], l[5], l[6], 0); }
    if (r->mode == TORCH) constant(66, r->torch[0], r->torch[1], r->torch[2], 1), constant(67, 0, 0, 0, 1/(r->reach*r->reach)), constant(68, r->key[0]*.5f, r->key[1]*.5f, r->key[2]*.5f, 0);
    else { float d = r->sun[1]*.5f; constant(66, r->sun[0], r->sun[1], r->sun[2], 0); constant(67, 0, 0, 0, 0); constant(68, r->key[0]*d, r->key[1]*d, r->key[2]*d, 0); }
    constants(65, r->skyv, 1); constants(72, r->webv, 1); constant(69, m[0], m[1], m[2], 0); constant(70, m[3], m[4], m[5], 0); constant(71, 22, r->pane*.5f, 1, r->t*.03f);
    set(0x2a8, (u32)r->fogc[0] | (u32)r->fogc[1] << 8 | (u32)r->fogc[2] << 16 | 0xff000000);
}
static float M[4][4];
static void torch(const Row *r) {       /* the same from a lamp */
    float z[3], x[3], y[3], l; for (int i = 0; i < 3; i++) z[i] = r->look[i]-r->torch[i]; l = 1/sqrtf_(z[0]*z[0]+z[1]*z[1]+z[2]*z[2]); for (int i = 0; i < 3; i++) z[i] *= l; l = 1/sqrtf_(z[0]*z[0]+z[2]*z[2]+1e-6f); x[0] = -z[2]*l; x[1] = 0; x[2] = z[0]*l;
    y[0] = z[1]*x[2]-z[2]*x[1]; y[1] = z[2]*x[0]-z[0]*x[2]; y[2] = z[0]*x[1]-z[1]*x[0]; float f = DEEPW/2/r->lens, n = 60, far = r->reach, k = far/(far-n)*16777215.f, a = 0, b = 0, c = 0; for (int i = 0; i < 3; i++) a -= x[i]*r->torch[i], b -= y[i]*r->torch[i], c -= z[i]*r->torch[i];
    for (int i = 0; i < 4; i++) { float p = i < 3 ? x[i] : a, q = i < 3 ? y[i] : b, s = i < 3 ? z[i] : c; M[0][i] = p*f+s*(DEEPW/2); M[1][i] = q*f+s*(DEEPW/2); M[2][i] = (s-(i == 3 ? n : 0))*k; M[3][i] = s; }
}
static void light(const Row *r) {       /* the map of the shadows: the world from the great light */
    M[3][0] = M[3][1] = M[3][2] = 0; M[3][3] = 1; if (r->mode == TORCH) { torch(r); return; }
    float z[3] = { r->sun[0], r->sun[1], r->sun[2] }, l = 1/sqrtf_(z[0]*z[0]+z[2]*z[2]+1e-6f), x[3] = { z[2]*l, 0, -z[0]*l }, y[3] = { z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0] }, k = DEEPW/2/r->wide, a = 0, b = 0, c = 0;
    for (int i = 0; i < 3; i++) a += x[i]*r->look[i], b += y[i]*r->look[i], c += z[i]*r->look[i];
    a = (int)(a*k)/k; b = (int)(b*k)/k; const float K = 16777215.f/8000; for (int i = 0; i < 3; i++) M[0][i] = x[i]*k, M[1][i] = -y[i]*k, M[2][i] = -z[i]*K;
    M[0][3] = DEEPW/2-a*k; M[1][3] = DEEPW/2+b*k; M[2][3] = (4000+c)*K;
}
static void stream(int i, u32 at, u32 how) { set(0x1720+i*4, at); set(0x1760+i*4, how); }
static inline void four(u32 at, float x, float y, float z, float w) { to(0x1a00+at*16, 4); *P++ = bits(x); *P++ = bits(y); *P++ = bits(z); *P++ = bits(w); }
static void draw(int pass, u32 only) {       /* pass 0: shadows; 1: the mirror; 2: the picture itself; only: with LAST or without */
    int kind = -2, state = -1, wet = -1;
    for (u32 n = 0; n < now_->many; n++) {
        const Item *it = &I[n]; if (pass == 0 ? !(it->flags & CASTS) : (it->flags & LAST) != only || (pass == 1 ? !(it->flags & DOUBLED) : it->flags & UNSEEN)) continue;
        const Solid *s = solid(it->solid); const Part *q = AT(s->at); float k = it->size/256.f/8192, m[12]; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m[i*4+j] = it->m[i*3+j]*k;
        m[3] = it->x; m[7] = it->y; m[11] = it->z; constants(0, m, 3); u32 c = it->color; constant(3, (c >> 16 & 255)/255.f, (c >> 8 & 255)/255.f, (c & 255)/255.f, (c >> 24)/255.f); int soft = it->flags & SOFT; constant(25, soft ? 0 : it->k/255.f, now_->t, 0, 0);
        if (soft) {
            float curl = it->curl/1000.f, ph = it->phase/1000.f, much = it->k/255.f, x = 0, y = 0, line[34][4];
            for (int i = 0; i <= 33; i++) { float u = i/32.f, g = -.35f*curl+curl*2.7f*u*u+much*(1.1f*u*sinf_(ph-u*4.2f)+.5f*u*u*sinf_(ph*1.7f-u*7)); line[i][0] = x; line[i][1] = y; line[i][2] = sinf_(g); line[i][3] = cosf_(g); x += line[i][2]*(330/32.f); y += line[i][3]*(330/32.f); }
            constants(30, line[0], 34);
        }
        for (u32 p = 0; p < s->parts; p++, q++) {
            if (pass == 0 && !(q->kind & LIT)) continue;
            if (pass == 0) use(q->soft ? VP_DEPTH_ARM : VP_DEPTH);
            else {
                int glass = q->kind & GLASS, lit = !glass && q->kind & LIT, fog = !(q->kind & NOFOG), b = q->kind & ADD ? 2 : it->flags & LAST ? 1 : 0, mode = now_->mode, k2 = glass ? 7 : !lit ? fog ? 1 : 2 : q->kind & CHROME ? 3 : q->kind & CARVED ? 4 : mode == WEB ? 5 : mode == TORCH ? 6 : 0;
                if (glass && (pass == 1 || now_->pane <= 0)) continue;
                static const u8 way[8][2] = { { VP_SKIN, VP_ARM }, { VP_PLAIN, VP_PLAIN }, { VP_PLAIN, VP_PLAIN }, { VP_CHROME, VP_CHROME }, { VP_CARVED, VP_CARVED }, { VP_WEB, VP_ARM_WEB }, { VP_TORCH, VP_ARM_TORCH }, { VP_PANE, VP_PANE } }; use(way[k2][q->soft != 0]);
                if (k2 != kind) {
                    kind = k2; int cube = H->fixed[F_CUBE]; if (k2 == 1 || k2 == 2) plain_mix(fog); else if (k2 == 7) pane_mix(now_), plain(1, COPY, 640, 480, 2560), picture(2, now_->sky); else { picture(1, cube); picture(2, k2 == 3 ? (int)now_->sky : k2 == 5 ? (int)now_->web : cube); }
                    if (k2 == 0) skin_mix(now_), wet = -1; else if (k2 == 3) chrome_mix(now_); else if (k2 == 4) carved_mix(now_); else if (k2 == 5) web_mix(now_); else if (k2 == 6) torch_mix(now_);
                }
                if (!k2) { int g = q->kind & WET ? 1 : 0; if (g != wet) { wet = g; set(0xa60+24, rgb(now_->key, g ? now_->gloss : now_->gloss*.22f)); } }
                if (b != state) blend(state = b); picture(0, q->pic >= 0 ? q->pic : (int)H->fixed[F_WHITE]);
            }
            u32 place = where(q->a), b = where(q->b); stream(0, place, 24 << 8 | 0x32); stream(1, place+12, 24 << 8 | 0x32); if (pass) stream(3, b, 12 << 8 | 0x40), stream(9, b+4, 12 << 8 | 0x22);
            if (q->pose) stream(4, where(q->pose), 24 << 8 | 0x32), stream(5, where(q->pose)+12, 24 << 8 | 0x32); else set(0x1770, 2), set(0x1774, 2), four(4, 0, 0, 0, 0), four(5, 0, 0, 0, 0);
            if (q->soft) stream(6, where(q->soft), 4 << 8 | 0x12); else set(0x1778, 2);
            if (q->along && pass) stream(7, where(q->along), 16 << 8 | 0x42); else set(0x177c, 2);
            *P++ = where(q->list) | 2; corners += q->many;
        }
    }
}
static void bare(void) { for (int i = 0; i < 16; i++) set(0x1760+i*4, 2); set(0x30c, 0); set(0x35c, 0); set(0x308, 0); use(VP_FLAT); }
/* a flat piece of the picture; t: for each of the four units, where it begins and ends in its own points */
static void flat(float x0, float y0, float x1, float y1, const float (*t)[4], int many, const float *c) {
    set(0x17fc, 8); for (int i = 0; i < 4; i++) { int u = i == 1 || i == 2, v = i > 1; if (c) four(3, c[0], c[1], c[2], c[3]); for (int k = 0; k < many; k++) four(9+k, t[k][u*2], t[k][v*2+1], 0, 1); four(0, u ? x1 : x0, v ? y1 : y0, 0, 1); } set(0x17fc, 0);
}
/* ---- the street: a net on the screen, whose corners look where they meet the ground ---- */
enum { NX = 28, NY = 30 }; static u16 net[NX*NY*6] __attribute__((aligned(16))); static float streets[2][(NX+1)*(NY+1)][6] __attribute__((aligned(16)));
static void street(const Row *r, int half) {
    const float *m = r->R, f = sw*.875f, cx = sw/2, cy = sh/2; float (*v)[6] = streets[half], ux[3], uy[3], uz[3]; for (int i = 0; i < 3; i++) ux[i] = m[i]/f, uy[i] = -m[3+i]/f, uz[i] = -m[6+i];
    float top = uy[1] < -1e-7f ? cy+(-.002f-uz[1])/uy[1] : 0; if (top >= sh) return; if (top < 0) top = 0;       /* below this line of the picture there is the ground */
    int n = 0; for (int j = 0; j <= NY; j++) { float k = (float)j/NY, y = top+(sh-top)*k*(k*.75f+.25f); for (int i = 0; i <= NX; i++, n++) { float x = sw*i/NX; v[n][0] = x-cx; v[n][1] = y-cy; v[n][2] = x; v[n][3] = y; v[n][4] = x*(320/sw); v[n][5] = y*(240/sh); } }
    use(r->mode == TORCH ? VP_STREET_TORCH : VP_STREET); constant(10, .06f+.10f*r->wet, .85f*r->wet, r->tile, 0); constant(28, ux[0], ux[1], ux[2], 0); constant(29, uy[0], uy[1], uy[2], 0); constant(27, uz[0], uz[1], uz[2], 0);
    static const Stage q[] = {
        { IN(T3, V1, V0, Z | O), OUT(0, 0, R1, 0x10), IN(V0 | A, Z | O, T0 | A, C0 | A), OUT(0, 0, R0, 0) },
        { IN(R1, T2, Z, Z), OUT(R0, 0, 0, 0), IN(T0 | A, R0 | A, Z, Z), OUT(R1, 0, 0, 0x10) },
        { IN(R0, R1 | A | O, T1, R1 | A), OUT(0, 0, R0, 0), IN(Z | O, Z | O, Z, Z), OUT(R0, 0, 0, 0) } };
    mix(q, 3, 1 | 6 << 5 | 1 << 10 | 2 << 15, FOGGED, ALPHA); set(0xa60, (u32)(r->wet*40) << 24); set(0xa60+8, 0); set(0xa60+4, 0);
    int k = (int)(r->t*24) % RIPPLES; picture(0, H->fixed[F_RIPPLE]+k); plain(1, SMALL, 320, 240, 1280); picture(2, r->ground); float b = r->bump; to(0x1b68, 4); *P++ = bits(b); *P++ = 0; *P++ = 0; *P++ = bits(b);
    for (int i = 0; i < 16; i++) set(0x1760+i*4, 2); stream(0, (u32)v, 24 << 8 | 0x22); stream(9, (u32)v+8, 24 << 8 | 0x22); stream(10, (u32)v+16, 24 << 8 | 0x22); blend(0); set(0x308, 0);
    set(0x17fc, 5); u32 left = NX*NY*3, *w = (u32 *)net; while (left) { u32 c = left < 1024 ? left : 1024; *P++ = 0x40000000 | c << 18 | 0x1800; memcpy(P, w, c*4); P += c; w += c; left -= c; } set(0x17fc, 0); corners += NX*NY*6; set(0x308, 1);
}
enum { DROPS = 1300 }; static float drops[DROPS*4][7] __attribute__((aligned(16)));
static void rain(const Row *r) {
    int n = DROPS*r->rain; if (n < 1) return; float box = 1500, fall = r->t*1900; use(VP_RAIN); plain_mix(0); blend(1); picture(0, H->fixed[F_DROP]); set(0x308, 0);
    constant(3, .74f, .82f, 1, .34f); constant(27, 0, box, 1.1f, 1/260.f); constant(28, 8-r->eye[0]/box+r->t*180/box, 8000-fall/box-r->eye[1]/box, 8-r->eye[2]/box, 0); constant(29, -7, 74, 0, 0);
    for (int i = 0; i < 16; i++) set(0x1760+i*4, 2); stream(0, (u32)drops, 28 << 8 | 0x32); stream(1, (u32)drops+12, 28 << 8 | 0x22); stream(9, (u32)drops+20, 28 << 8 | 0x22); four(3, 1, 1, 1, 1);
    set(0x17fc, 8); for (int at = 0; at < n*4; at += 256) set(0x1810, ((n*4-at < 256 ? n*4-at : 256)-1) << 24 | at); set(0x17fc, 0); corners += n*4; set(0x308, 1);
}
static void confetti(const Row *r) {
    int n = (int)(DROPS*r->confetti)/8*8; if (n < 8) return; float box = 1500; use(VP_CONFETTI); plain_mix(0); blend(0); picture(0, H->fixed[F_WHITE]); set(0x308, 0); static const float C[8][3] = { { 1, .3f, .5f }, { 1, .8f, .25f }, { .35f, .85f, 1 }, { .55f, 1, .45f }, { .8f, .5f, 1 }, { 1, .55f, .2f }, { 1, 1, 1 }, { .3f, .55f, 1 } };
    constant(27, 0, box, 9*sw*.875f, 1); constant(28, 8-r->eye[0]/box+r->t*60/box, 8000-r->t*230/box-r->eye[1]/box, 8-r->eye[2]/box, 0); constant(29, 3, 15, 4, 0); constant(30, 91, r->t*1.7f, 0, 0);
    for (int i = 0; i < 16; i++) set(0x1760+i*4, 2); stream(0, (u32)drops, 28 << 8 | 0x32); stream(1, (u32)drops+12, 28 << 8 | 0x22); stream(9, (u32)drops+20, 28 << 8 | 0x22); four(3, 1, 1, 1, 1);
    for (int k = 0; k < 8; k++) { constant(3, C[k][0], C[k][1], C[k][2], 1); set(0x17fc, 8); for (int at = k*n/2; at < (k+1)*n/2; at += 256) { int m = (k+1)*n/2-at; set(0x1810, ((m < 256 ? m : 256)-1) << 24 | at); } set(0x17fc, 0); } corners += n*4; set(0x308, 1);
}
/* ---- a whole picture ---- */
static void paint(const Row *r, u32 fb, int half) {
    program = -1; for (int i = 0; i < 4; i++) bound[i] = -1; corners = 0; I = (const Item *)(r+1);
    /* 1: how far everything is from the great light */
    light(r); now_ = r; mirrored = 0; for (int i = 0; i < 4; i++) off(i); target(FB0, DEEP, DEEPW, DEEPW, 4096, 4096); set(0x358, 0); set(0x35c, 1); set(0x30c, 1); clear(3, 0); set(0x304, 0); set(0x308, 1); set(0x39c, 0x405);
    { static const Stage q = { IN(V0, Z | O, Z, Z), OUT(R0, 0, 0, 0), IN(Z | O, Z | O, Z, Z), OUT(R0, 0, 0, 0) }; mix(&q, 1, 0, BARE, ALPHA); } constants(4, M[0], 4); constant(24, 0, .5f, 1, 2); constant(27, 0, 0, 32, 0); draw(0, 0);
    set(0x358, 0x01010101); set(0x110, 0);
    bound[3] = -1; unit(3, DEEP, 0x12e20, 0x30303, 0x01010000, 4096, DEEPW << 16 | DEEPW);
    float b[4][4]; memcpy(b, M, sizeof b); if (r->mode == TORCH) for (int i = 0; i < 4; i++) b[2][i] -= M[3][i]*9000+(i == 3 ? 6*16777215.f : 0); else b[2][3] -= 14*16777215.f/8000; constants(21, b[0], 3); constants(64, b[3], 1);
    /* 2: the world upside down, for the wet street; 3: the world */
    u32 back = (u32)r->fogc[0] << 16 | (u32)r->fogc[1] << 8 | (u32)r->fogc[2];
    if (r->wet > 0) { target(SMALL, SMALLZ, 320, 240, 1280, 1280); set(0x35c, 1); clear(0xf3, back); view(r, 320, 240, 1); set(0x39c, 0x404); draw(1, 0); draw(1, LAST); set(0x39c, 0x405); }
    target(fb, ZETA, 640, 480, 2560, 2560); set(0x35c, 1); set(0x30c, 1); clear(0xf3, back); view(r, 640, 480, 0); draw(2, 0); if (r->wet >= 0) street(r, half);
    if (r->pane > 0) {      /* glass shows what is behind it: a copy of the picture as it is now */
        set(0x110, 0); target(COPY, ZETA, 640, 480, 2560, 2560); bare(); set(0x304, 0); for (int i = 1; i < 4; i++) off(i), bound[i] = -1; plain(0, fb, 640, 480, 2560); plain_mix(0); const float t[1][4] = { { 0, 0, 640, 480 } }, c[4] = { 1, 1, 1, 1 }; flat(0, 0, 640, 480, t, 1, c);
        set(0x110, 0); target(fb, ZETA, 640, 480, 2560, 2560); set(0x30c, 1); set(0x308, 1); unit(3, DEEP, 0x12e20, 0x30303, 0x01010000, 4096, DEEPW << 16 | DEEPW);
    }
    draw(2, LAST); if (r->confetti > 0) confetti(r); rain(r);
    /* 4: what is bright spreads round itself: smaller, across, down, and back on top */
    bare(); set(0x304, 0); for (int i = 0; i < 4; i++) off(i);
    if (r->bloom > 0) {
        target(GLOW0, SMALLZ, 160, 120, 640, 1280); static const Stage q[] = { { IN(T0, C0, T1, C0), OUT(0, 0, R0, 0), 0, 0 }, { IN(T2, C0, T3, C0), OUT(0, 0, R1, 0), 0, 0 }, { IN(R0, Z | O, R1, Z | O), OUT(0, 0, R0, 0), IN(Z | O, Z | O, Z, Z), OUT(R0, 0, 0, 0) } }, s = { IN(R0, R0, Z, Z), OUT(R0, 0, 0, 0), 0, 0 }; Stage w[4] = { q[0], q[1], q[2], s };
        const u32 all = 1 | 1 << 5 | 1 << 10 | 1 << 15; mix(w, 4, all, BARE, ALPHA); set(0xa60, 0x40404040); set(0xa64, 0x40404040); for (int i = 0; i < 4; i++) plain(i, fb, 640, 480, 2560);
        const float a[4][4] = { { -1, -1, 639, 479 }, { 1, -1, 641, 479 }, { -1, 1, 639, 481 }, { 1, 1, 641, 481 } }; flat(0, 0, 160, 120, a, 4, 0);
        for (int k = 0; k < 4; k++) {
            float d = k < 2 ? 1 : 2.4f, x = k & 1 ? 0 : d, y = k & 1 ? d : 0; u32 from = k & 1 ? GLOW1 : GLOW0, into = k & 1 ? GLOW0 : GLOW1; set(0x110, 0); target(into, SMALLZ, 160, 120, 640, 1280); mix(q, 3, all, BARE, ALPHA); for (int i = 0; i < 4; i++) plain(i, from, 160, 120, 640);
            float g[4][4]; for (int i = 0; i < 4; i++) { float o = (i-1.5f)*1.5f; g[i][0] = o*x; g[i][1] = o*y; g[i][2] = 160+o*x; g[i][3] = 120+o*y; } flat(0, 0, 160, 120, (const float (*)[4])g, 4, 0);
        }
        set(0x110, 0); target(fb, ZETA, 640, 480, 2560, 2560); plain(0, GLOW0, 160, 120, 640); for (int i = 1; i < 4; i++) off(i); plain_mix(0); set(0x304, 1); set(0x344, 1); set(0x348, 1); const float t[1][4] = { { 0, 0, 160, 120 } }, c[4] = { r->bloom, r->bloom, r->bloom, 1 }; flat(0, 0, 640, 480, t, 1, c);
    } else plain_mix(0);
    /* 5: words, and what covers all */
    set(0x304, 1); set(0x344, 0x302); set(0x348, 0x303); const float t[1][4] = { { 0, 0, 1, 1 } };
    if (r->word > 0 && r->worda > 0) { const float c[4] = { 1, 1, 1, r->worda }; picture(0, ((const u32 *)AT(mine->word_at))[(int)r->word-1]); flat(64, 398, 576, 462, t, 1, c); }
    if (r->over[3] > 0) { picture(0, H->fixed[F_WHITE]); flat(0, 0, 640, 480, t, 1, r->over); }
    set(0x30c, 1); set(0x35c, 1); set(0x308, 1);
}
/* the disc is read all the time, in the order in which things are wanted: a scene's drawer into the one of two that is free, then
   its rows, round and round in BLOCKS blocks */
static u32 loading, phase, pos, block, showing, shown, slot[2] = { 99, 99 }, asked;
static void pump(void) {
    if (!disc_done()) return;
    if (asked) { asked = 0; pos += 16; const Scene *q = &D->scene[loading]; if (!phase) { if (pos*2048 >= q->size) slot[loading & 1] = loading, phase = 1, pos = 0; } else if (pos*2048 >= BLOCK) { pos = 0; block++; if (block == (loading+1 < D->scenes ? q[1].block : D->blocks)) loading++, phase = 0; } }
    if (loading >= D->scenes) return; const Scene *q = &D->scene[loading];
    if (!phase) { if (loading > showing+1) return; if (!pos) { if (slot[loading & 1] == loading) { phase = 1; return; } slot[loading & 1] = 99; } disc_ask(q->at+pos, 16, (u8 *)OWN+(loading & 1)*EACH+pos*2048); }
    else { if (block >= shown+BLOCKS) return; disc_ask(q->rows_at+(block-q->block)*(BLOCK/2048)+pos, 16, (u8 *)ROWS+block % BLOCKS*BLOCK+pos*2048); }
    asked = 1;
}
static void hum(void) { if (!talk.step) song_more(); pump(); }
/* picture n is the next: its row, when it and its scene are here */
static const Row *row(u32 n, int jump) {
    u32 at = D->row_at[n], b = at/BLOCK, k = 0; while (k+1 < D->scenes && n >= D->scene[k+1].row) k++;
    if (jump) { while (!disc_done()); asked = 0; loading = k; phase = 0; pos = 0; block = b; } showing = k; shown = b; while (block <= b || slot[k & 1] != k) hum();
    own = OWN+(k & 1)*EACH; mine = (const Head *)own; return (const Row *)(ROWS+b % BLOCKS*BLOCK+at % BLOCK);
}
static void vblank(void) { while (!(NV(0x600100) & 1)) hum(); NV(0x600100) = 1; }
void main(void) {
    talk.state = 1; chip(); talk.chip = 0; kick(); talk.state = 2;
    { u32 n = 0; for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { u32 a = j*(NX+1)+i, b = a+NX+1; u16 q[6] = { a, b, b+1, a, b+1, a+1 }; for (int k = 0; k < 6; k++) net[n++] = q[k]; }
      u32 s = 7; for (int i = 0; i < DROPS; i++) { float p[3]; for (int k = 0; k < 3; k++) { s = s*1664525+1013904223; p[k] = (s >> 8 & 0xffff)/65536.f; } for (int k = 0; k < 4; k++) { float *d = drops[i*4+k]; int e = k > 1, w = k == 1 || k == 2; d[0] = p[0]; d[1] = p[1]; d[2] = p[2]; d[3] = e; d[4] = w ? 1 : -1; d[5] = w; d[6] = e; } } }
    disc_read(32, 32, (void *)INDEX); talk.state = 3; talk.shot = D->magic; disc_read(D->shared_at, (D->shared+2047)/2048, (void *)SHARED); talk.state = 4; talk.shot = 0; talk.pictures = D->rows; song_start(AT(H->song));
    u32 n = 0, half = 0, fresh = 1, done = 0, last = 0x7fffffff; talk.state = 5; NV(0x600100) = 1;
    for (;;) {
        u32 ask = talk.ask; if (ask) { while (ask == n) { if (!talk.step) vblank(); ask = talk.ask; if (!ask) break; } if (ask && ask <= D->rows) { if (ask != n+1) song_go = 0; n = ask-1; } }
        if (n >= D->rows) n = 0, song_go = 0; if (n == 0 && !talk.step) song_go = 1;
        const Row *r = row(n, n != last+1); last = n; song_muffle = r->muffle; u64 t0 = ticks(); u32 *start = P; half ^= 1; u32 base = PUSH+(half ? HALF : 0); *P++ = base | 1; P = (u32 *)base; (void)start;
        paint(r, half ? FB1 : FB0, half); set(0x110, 0); set(0x1d6c, (u32)&flag); set(0x1d70, ++done); kick(); { u32 used = (u32)P-base; if (used > talk.chip) talk.chip = used; } u32 busy = (u32)(ticks()-t0)/MHZ; talk.busy = busy; if (busy > talk.heavy) talk.heavy = busy; talk.corners = corners;
        while (flag != done) hum(); n++; song_want = n;
        if (!talk.step) { if (NV(0x600100) & 1 && !fresh) talk.late++; else vblank(); } NV(0x600100) = 1; fresh = 0;
        NV(0x600800) = half ? FB1 : FB0;
        if (talk.step) {            /* for the film: the picture and its sound are left where they can be read from outside */
            memcpy((void *)SHOT, (void *)(talk.step == 2 ? SMALL : half ? FB1 : FB0), 640*480*4); static u32 part; u32 many = 800+(part += 4, part >= 5 ? (part -= 5, 1) : 0); if (n == 1) song_go = 1, part = 0; song_piece((s16 *)SOUND, many); talk.shot = many;
        }
        talk.song = song_tick; talk.now = n;
    }
}
void *memcpy(void *d, const void *s, __SIZE_TYPE__ n) { void *o = d; u32 w = n >> 2; n &= 3; __asm__ volatile("rep movsl" : "+D"(d), "+S"(s), "+c"(w) :: "memory"); __asm__ volatile("rep movsb" : "+D"(d), "+S"(s), "+c"(n) :: "memory"); return o; }
void *memset(void *d, int v, __SIZE_TYPE__ n) { void *o = d; __asm__ volatile("rep stosb" : "+D"(d), "+c"(n) : "a"(v) : "memory"); return o; }
