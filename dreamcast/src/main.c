/* The Dreamcast's demo: reads its scenes from the disc, one while the one before plays (made by gen/assets.py), and draws them, sixty pictures a second at 640x480.
   The scenery stands still and is lit beforehand; who moves is lit here, corner by corner; the shadows are volumes that
   the PowerVR cuts out of the picture by itself, and what shows through is put in order by it, point by point. */
#include <kos.h>
#include <string.h>
#include <dc/sound/sound.h>
#include <dc/sound/aica_comm.h>
#include <dc/cdrom.h>
#include <kos/thread.h>
#include <kos/sem.h>

static uint8_t *blob, *shelf;           /* the scene that plays: all of it but its pictures, and its pictures, which stay only until the PowerVR has them */

#ifdef CLOCKS
static uint64_t clk[4], last; 
#define CLOCK(k) { uint64_t q = perf_cntr_timer_ns(); if (k) clk[k] += q-last; last = q; }
#else
#define CLOCK(k)
#endif
typedef struct { uint32_t pictures, rows, solids, solid_at, textures, texture_at, still, still_at, words, word_at, hulls, hull_at; } Head;
typedef struct { uint16_t w, h; uint32_t format, bytes, at; } Texture;              /* format: KOS's PVR_TXRFMT_ bits */
typedef struct { float x, y, z, u, v; union { struct { uint32_t argb, plain, bump; } s;       /* its colour under a relief, and without */ float n[3]; }; } Corner;
typedef struct { uint32_t kind; int32_t texture, bump; uint32_t corners, corner_at, strips, strip_at, pose_at; } Part;
typedef struct { float radius; uint32_t parts, part_at; float x, y, z; } Solid;
typedef struct { float x, y, z; uint16_t solid; uint8_t arg, flags; uint32_t color; int16_t m[9], size, link, pad; } Item;            /* link: which one it is in the row after, or -1 */
typedef struct { float eye[3], r[9], sun[3], lamp[4], fog[2], shade; uint32_t fogged, warm, cold, over; uint16_t items, word; float drift, wind; uint8_t open[128]; } Row;                    /* one every two pictures; lamp: where the light is if it is near, and how far it reaches; open: which of the still ones are not hidden */
typedef struct { float radius; uint32_t corners, corner_at, faces, face_at, edges, edge_at; float x, y, z; } Hull;
typedef struct { uint32_t at, bytes, samples, rate; int32_t loop; } Sound;
typedef struct { uint32_t when; uint8_t what, voice, sound, volume, pan, pad; uint16_t field; uint32_t freq; } Note;
enum { LIT = 1, BLEND = 2, ADD = 4, SHADED = 8, TWOSIDED = 16, NOFOG = 32, WAVE = 64, MOVES = 128, CLAMP = 256, ALPHA = 512, NOMIP = 1024, CARVED = 2048 };
/* what the outside may ask, and what it is told: gen/../flycast.py finds it by its first four words */
volatile struct { uint32_t magic[4], at, ask, now, busy, wait, corners, faces, mods, vertex_bytes, late; } talk __attribute__((aligned(32))) = { { 0x4f58412e, 0x4b4e494c, 0x4e4f454e, 0x2e43442e } };

static const Head *H; static const Texture *T; static pvr_ptr_t *tex; static uint32_t samples[64];
static const Row *R; static Item I[512]; static float V3[9], E[3]; static pvr_dr_state_t dr; static uint32_t tri, cor, mods;
#define AT(o) ((const void *)(blob+(o)))
#define ROOM (13312*1024)       /* for the scene that plays and the next one */
#define FOCAL 560.f
#define NEAR 9.f
#define DEEP 8.f              /* everything this many times nearer to the PowerVR, or what is far would lie behind its background */
#define FINE 1900.f          /* up to here the reliefs are drawn */
static float shine_of[65];

/* ---- corners: from the world to the picture; what comes out is ready for the TA */
typedef struct { uint32_t flags; float x, y, w, u, v; uint32_t argb, oargb; } Out;          /* before the division: x, y on the picture times w */
static Out room_for[4096] __attribute__((aligned(32))), *out = room_for;
static Out kept[8192] __attribute__((aligned(32))); static int kept_n, kept_at;         /* the corners of carved stone, reckoned with the colours, that the reliefs want again in the same order */
static inline int clampi(int v) { return v < 0 ? 0 : v > 255 ? 255 : v; }
static matrix_t M __attribute__((aligned(32)));
static void load(const float *m, const float *at, float size) {          /* solid to picture: V3 (m p size + at - eye) */
    float d[3] = { at[0]-E[0], at[1]-E[1], at[2]-E[2] };
    for (int r = 0; r < 3; r++) {
        for (int c = 0; c < 3; c++) M[c][r] = (V3[r*3]*m[c]+V3[r*3+1]*m[3+c]+V3[r*3+2]*m[6+c])*size;
        M[3][r] = V3[r*3]*d[0]+V3[r*3+1]*d[1]+V3[r*3+2]*d[2];
    }
    for (int c = 0; c < 4; c++) { float x = M[c][0], y = M[c][1], z = M[c][2]; M[c][0] = x*FOCAL-z*320.f; M[c][1] = -y*FOCAL-z*240.f; M[c][2] = 0; M[c][3] = -z; }
    M[3][2] = 1; mat_load(&M);
}
static float unit[9] = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }, zero[3];

typedef struct { const float *m, *at; float size; int fine, arg; uint32_t color; float t, wind; } How;
static inline void place(Out *o, float x, float y, float w, int whole) { if (whole) { float z = frsqrt(w*w); o->x = x*z; o->y = y*z; o->w = z*DEEP; } else { o->x = x; o->y = y; o->w = w; } }       /* whole: divided here, once for each corner */
/* the angle of a direction, 0 to 255 the whole way round, from where the reliefs begin to count */
static inline uint32_t angle(float y, float x) { float a = fabsf(x), b = fabsf(y), m = a > b ? a : b, k = m > 1e-6f ? (a > b ? b : a)/m : 0, t = k*(.9724f-.1919f*k*k); if (b > a) t = 1.5708f-t; if (x < 0) t = 3.14159f-t; if (y < 0) t = -t; return (uint32_t)(int)((t+.785398f+6.283185f)*40.7437f) & 255; }
/* stone whose light moves, or that moves itself: how it looks and which way u grows are kept in bytes; pass 1 tells the relief where the light comes from */
/* the light on stone is reckoned again every fourth picture, a fourth of the solids at a time; only the places change each time */
typedef struct { uint32_t at, when; } Slot; static Slot *slots; static uint32_t (*light)[2], turn; static int slot;
static float byte_of[256], side_of[66];            /* a byte as -1 to 1; the sine that goes with a cosine */
#define B(v) byte_of[(v) & 255]
static void carved(const Part *p, const How *h, int pass, int whole) {
    int fine = h->fine && p->bump >= 0; if (pass) { if (kept_at+(int)p->corners <= kept_n) { out = &kept[kept_at]; kept_at += p->corners; } return; }
    out = room_for;
    Out *also = fine && kept_n+p->corners <= 8192 ? &kept[kept_n] : 0; if (also) kept_n += p->corners;
    const Corner *c = AT(p->corner_at); Out *o; const float *m = h->m; int lamp = R->lamp[3] > 0; float L[3], q[3], one = 1/h->size;
    for (int i = 0; i < 3; i++) q[i] = lamp ? R->lamp[i]-h->at[i] : R->sun[i];
    for (int i = 0; i < 3; i++) L[i] = (m[i]*q[0]+m[3+i]*q[1]+m[6+i]*q[2])*(lamp ? one : 1);
    uint32_t wa = R->warm, co = R->cold, cl = h->color; float reach = lamp ? R->lamp[3]*R->lamp[3]*one*one : 1, up[3] = { m[3], m[4], m[5] }, over = 1/reach;
    float wr = wa >> 16 & 255, wg = wa >> 8 & 255, wb = wa & 255, cr = co >> 16 & 255, cg = co >> 8 & 255, cb = co & 255, tr = (cl >> 16 & 255)/65025.f, tg = (cl >> 8 & 255)/65025.f, tb = (cl & 255)/65025.f;
    Slot *sl = h->m == unit || p->corners > 250 ? &slots[slot] : 0; uint32_t (*lt)[2] = sl ? &light[sl->at] : 0; int again = sl && sl->when && turn-sl->when < 4 && (turn+slot)%4 && fine;
    /* in four small turns, since the chip has sixteen registers for numbers with a point */
    static struct { float x, y, z, w, d, far, f, k; } l[4096]; int n = p->corners; o = out;
    for (int i = 0; i < n; i++, o++) { float x = c[i].x, y = c[i].y, z = c[i].z, w = 1; __builtin_prefetch(&c[i+2]); mat_trans_nodiv(x, y, z, w); place(o, x, y, w, whole); o->u = c[i].u; o->v = c[i].v; o->oargb = 0; }
    if (again) { o = out; for (int i = 0; i < n; i++, o++, also++) { o->argb = lt[i][0]; if (!also) continue; also->x = o->x; also->y = o->y; also->w = o->w; also->u = o->u; also->v = o->v; also->argb = 0xffffffff; also->oargb = lt[i][1]; } return; }
    if (sl && fine) sl->when = turn;
    if (lamp) { float a = L[0], b = L[1], g = L[2]; for (int i = 0; i < n; i++) { float x = a-c[i].x, y = b-c[i].y, z = g-c[i].z, d = fipr_magnitude_sqr(x, y, z, .1f), k = frsqrt(d), t = frsqrt(1+d*over); t *= t; l[i].x = x*k; l[i].y = y*k; l[i].z = z*k; l[i].w = 0; l[i].far = t*t; } }
    else for (int i = 0; i < n; i++) { l[i].x = L[0]; l[i].y = L[1]; l[i].z = L[2]; l[i].w = 0; l[i].far = 1; }
    o = out;
    for (int i = 0; i < n; i++, o++) {
        uint32_t q = c[i].s.plain, a = c[i].s.argb; float nx = B(q >> 16), ny = B(q >> 8), nz = B(q), d = fipr(nx, ny, nz, 0, l[i].x, l[i].y, l[i].z, 0), k = d > .08f ? .6f : d > 0 ? d*7.5f : 0; if (d < 0) d = 0; l[i].d = d; l[i].k = k;
        float u = .62f+.38f*fipr(nx, ny, nz, 0, up[0], up[1], up[2], 0), f = 1; if (fine) { f = 1-k*.88f+k*d*.9f; f = frsqrt(f*f); if (f > 1.5f) f = 1.5f; } d *= l[i].far*f; u *= f;
        o->argb = (a & 0xff000000) | clampi((cr*u+wr*d)*(a >> 16 & 255)*tr) << 16 | clampi((cg*u+wg*d)*(a >> 8 & 255)*tg) << 8 | clampi((cb*u+wb*d)*(a & 255)*tb); if (lt) lt[i][0] = o->argb;
    }
    if (!also) { if (sl) sl->when = 0; return; }
    o = out;
    for (int i = 0; i < n; i++, o++, also++) {
        uint32_t q = c[i].s.plain, t = c[i].s.bump; float nx = B(q >> 16), ny = B(q >> 8), nz = B(q), tx = B(t >> 16), ty = B(t >> 8), tz = B(t), k = l[i].k*255, d = l[i].d;
        also->x = o->x; also->y = o->y; also->w = o->w; also->u = o->u; also->v = o->v; also->argb = 0xffffffff;
        float bx = ny*tz-nz*ty, by = nz*tx-nx*tz, bz = nx*ty-ny*tx, a = fipr(l[i].x, l[i].y, l[i].z, 0, bx, by, bz, 0), b = fipr(l[i].x, l[i].y, l[i].z, 0, tx, ty, tz, 0); if (t >> 31) a = -a;
        also->oargb = (uint32_t)(int)(255-k) << 24 | (uint32_t)(int)(k*d) << 16 | (uint32_t)(int)(k*side_of[(int)(d*64)]) << 8 | angle(a, b); if (lt) lt[i][1] = also->oargb;
    }
}
static void corners(const Part *p, const How *h, int pass, int whole) {
    const Corner *c = AT(p->corner_at); int n = p->corners; Out *o = out = room_for; float du = 0, dv = 0; cor += n;
    if (p->kind & CARVED) { carved(p, h, pass, whole); return; }
    if (p->kind & MOVES) { du = R->drift*.37f; dv = R->drift; du -= (int)du; dv -= (int)dv; if (pass) { du = -du*1.0f; dv = dv*2-(int)(dv*2); } }
    if (p->kind & LIT) {
        const float *m = h->m; float L[3], S[3], W[3]; const Corner *q = p->pose_at ? AT(p->pose_at) : 0; float k = h->arg/255.f; int a = h->color >> 24;
        /* the light, the way to the eye and the way in between, as the solid sees them */
        float sun[3] = { R->sun[0], R->sun[1], R->sun[2] }, far = 1; if (R->lamp[3] > 0) { float d = 0; for (int i = 0; i < 3; i++) { sun[i] = R->lamp[i]-h->at[i]; d += sun[i]*sun[i]; } float w = frsqrt(d+1), g = R->lamp[3]*R->lamp[3]; for (int i = 0; i < 3; i++) sun[i] *= w; far = g/(g+d); far *= far; }
        float e[3] = { E[0]-h->at[0], E[1]-h->at[1], E[2]-h->at[2] }, l = 1/fsqrt(fipr_magnitude_sqr(e[0], e[1], e[2], 0)+.01f); float half[3], lh = 0;
        for (int i = 0; i < 3; i++) { e[i] *= l; half[i] = e[i]+sun[i]; lh += half[i]*half[i]; } lh = frsqrt(lh+.0001f);
        for (int i = 0; i < 3; i++) { L[i] = m[i]*sun[0]+m[3+i]*sun[1]+m[6+i]*sun[2]; S[i] = (m[i]*half[0]+m[3+i]*half[1]+m[6+i]*half[2])*lh; W[i] = m[i]*e[0]+m[3+i]*e[1]+m[6+i]*e[2]; }
        float up[3] = { m[3], m[4], m[5] }, s = (q ? 1.f : h->arg/255.f)*far; uint32_t wa = R->warm, co = R->cold, cl = h->color;       /* arg: how far to the second pose, or how much sun gets there */
        float wr = (wa >> 16 & 255)*s, wg = (wa >> 8 & 255)*s, wb = (wa & 255)*s, cr = co >> 16 & 255, cg = co >> 8 & 255, cb = co & 255, tr = (cl >> 16 & 255)/255.f, tg = (cl >> 8 & 255)/255.f, tb = (cl & 255)/255.f;
        /* sixty-four corners at a time, in small turns that fit the registers: places, then all four looks with one product by a matrix, then colours */
        static matrix_t places __attribute__((aligned(32))), looks __attribute__((aligned(32))); static float nn[64][3], dot[64][4] __attribute__((aligned(32))); mat_store(&places); int two = p->kind & TWOSIDED, bends = p->kind & WAVE;
        for (int i = 0; i < 3; i++) { looks[i][0] = L[i]*.8f; looks[i][1] = S[i]*64; looks[i][2] = -W[i]; looks[i][3] = up[i]*.38f; } looks[3][0] = .2f; looks[3][1] = 0; looks[3][2] = 1; looks[3][3] = .62f;       /* the sun goes round the edge a little */
        float ar = cr*tr, ag = cg*tg, ab = cb*tb, br = wr*tr, bg = wg*tg, bb = wb*tb, gr = wr*s/255, gg = wg*s/255, gb = wb*s/255, er = (cr+wr*.25f)*.34f, eg = (cg+wg*.25f)*.34f, eb = (cb+wb*.25f)*.34f; uint32_t alpha = a << 24;
        for (int at = 0; at < n; at += 64, c += 64, o += 64) {
            int m = n-at < 64 ? n-at : 64; const float *look = c->n; int step = sizeof *c/4;
            if (at) mat_load(&places);
            if (q || bends) {
                look = nn[0]; step = 3;
                for (int i = 0; i < m; i++) {
                    float x = c[i].x, y = c[i].y, z = c[i].z, w = 1, nx = c[i].n[0], ny = c[i].n[1], nz = c[i].n[2]; __builtin_prefetch(&c[i+2]);
                    if (q) { __builtin_prefetch(&q[i+2]); x += (q[i].x-x)*k; y += (q[i].y-y)*k; z += (q[i].z-z)*k; nx += (q[i].n[0]-nx)*k; ny += (q[i].n[1]-ny)*k; nz += (q[i].n[2]-nz)*k; }
                    if (bends) { float b = h->t+x*.045f+h->at[2]*.02f; z += fsin(b)*c[i].v*h->wind*9; nx -= fcos(b)*c[i].v*h->wind*.45f; }
                    nn[i][0] = nx; nn[i][1] = ny; nn[i][2] = nz; mat_trans_nodiv(x, y, z, w); place(&o[i], x, y, w, whole); o[i].u = c[i].u+du; o[i].v = c[i].v+dv;
                }
                if (q) q += 64;
            } else for (int i = 0; i < m; i++) { float x = c[i].x, y = c[i].y, z = c[i].z, w = 1; __builtin_prefetch(&c[i+2]); mat_trans_nodiv(x, y, z, w); place(&o[i], x, y, w, whole); o[i].u = c[i].u+du; o[i].v = c[i].v+dv; }
            mat_load(&looks);
            for (int i = 0; i < m; i++, look += step) { float x = look[0], y = look[1], z = look[2], w = 1; mat_trans_nodiv(x, y, z, w); dot[i][0] = x; dot[i][1] = y; dot[i][2] = z; dot[i][3] = w; }
            for (int i = 0; i < m; i++) { float d = dot[i][0], u = dot[i][3]; if (two && d < .2f) d = .2f+(.2f-d)*.7f; if (d < 0) d = 0; o[i].argb = alpha | clampi(ar*u+br*d) << 16 | clampi(ag*u+bg*d) << 8 | clampi(ab*u+bb*d); }
            for (int i = 0; i < m; i++) { float g = dot[i][1], v = dot[i][2]; if (v > 1) v = 1; v = v*v*v; g = g > 0 ? shine_of[(int)g]*255 : 0; o[i].oargb = clampi(gr*g+er*v) << 16 | clampi(gg*g+eg*v) << 8 | clampi(gb*g+eb*v); }
        }
        mat_load(&places);
    } else {
        if (whole && !(p->kind & (WAVE | MOVES)) && h->color == 0xffffffff) {          /* most of the town */
            const Corner *e = c+n; int off = pass ? 0 : h->fine ? 0 : 1;
            for (; c < e; c++, o++) {
                float x = c->x, y = c->y, z = c->z, w = 1; __builtin_prefetch(c+2); mat_trans_nodiv(x, y, z, w); w = frsqrt(w*w);
                o->u = c->u; o->v = c->v; o->argb = off ? c->s.plain : c->s.argb; o->oargb = pass ? c->s.bump : 0; o->x = x*w; o->y = y*w; o->w = w*DEEP;
            }
            return;
        }
        uint32_t cl = h->color; int tint = cl != 0xffffffff, ca = cl >> 24, r = cl >> 16 & 255, g = cl >> 8 & 255, b = cl & 255; if (p->kind & MOVES && h->m != unit) du = dv = 0, dv = h->arg/256.f;
        for (int i = 0; i < n; i++, o++) {
            float x = c[i].x, y = c[i].y, z = c[i].z, w = 1; uint32_t q = h->fine ? c[i].s.argb : c[i].s.plain;
            if (p->kind & WAVE) y += fsin(h->t*.8f+x*.011f+z*.017f)*h->wind+fsin(h->t*.53f-x*.019f+z*.007f)*h->wind;
            mat_trans_nodiv(x, y, z, w);
            if (tint) q = ((q >> 24)*ca/255) << 24 | ((q >> 16 & 255)*r/255) << 16 | ((q >> 8 & 255)*g/255) << 8 | (q & 255)*b/255;
            place(o, x, y, w, whole); o->u = c[i].u+du; o->v = c[i].v+dv; o->argb = q; o->oargb = pass ? c[i].s.bump : 0;
        }
    }
}
static inline void give(const Out *o, uint32_t flags) {
    pvr_vertex_t *v = pvr_dr_target(dr); float z = 1/o->w; v->flags = flags; v->x = o->x*z; v->y = o->y*z; v->z = z*DEEP; v->u = o->u; v->v = o->v; v->argb = o->argb; v->oargb = o->oargb; pvr_dr_commit(v);
}
/* corners already divided go to the TA two words at a time, through the store queues */
static void ship(const uint16_t *s, const uint16_t *e) {
    pvr_dr_state_t q = dr;
    while (s < e) {
        int i = (int16_t)*s++; const Out *o = &out[i & 0x7fff]; uint32_t *d = (uint32_t *)pvr_dr_target(q);
        __asm__ __volatile__("fschg\n\tfmov.d @%0+,dr0\n\tfmov.d @%0+,dr2\n\tfmov.d @%0+,dr4\n\tfmov.d @%0+,dr6\n\tadd #32,%1\n\tfmov.d dr6,@-%1\n\tfmov.d dr4,@-%1\n\tfmov.d dr2,@-%1\n\tfmov.d dr0,@-%1\n\tfschg" : "+r"(o), "+r"(d) : : "fr0", "fr1", "fr2", "fr3", "fr4", "fr5", "fr6", "fr7", "memory");
        if (i < 0) *d = PVR_CMD_VERTEX_EOL;
        __asm__ __volatile__("pref @%0" : : "r"(d) : "memory");
    }
    dr = q;
}
static uint32_t mixc(uint32_t a, uint32_t b, int k) { uint32_t o = 0; for (int s = 0; s < 32; s += 8) { int p = a >> s & 255, q = b >> s & 255; o |= (uint32_t)clampi(p+(q-p)*k/256) << s; } return o; }
static void cut(const Out *a, const Out *b, Out *o) { float k = (NEAR-a->w)/(b->w-a->w); o->x = a->x+(b->x-a->x)*k; o->y = a->y+(b->y-a->y)*k; o->w = NEAR; o->u = a->u+(b->u-a->u)*k; o->v = a->v+(b->v-a->v)*k; o->argb = mixc(a->argb, b->argb, k*256); o->oargb = mixc(a->oargb, b->oargb, k*256); }
static void clipped(const Out *a, const Out *b, const Out *c) {
    const Out *q[3] = { a, b, c }; Out o[4]; int n = 0;
    for (int i = 0; i < 3; i++) { const Out *s = q[i], *e = q[(i+1)%3]; if (s->w >= NEAR) o[n++] = *s; if ((s->w >= NEAR) != (e->w >= NEAR)) cut(s, e, &o[n++]); }
    if (n < 3) return;
    give(&o[0], PVR_CMD_VERTEX); give(&o[1], PVR_CMD_VERTEX); if (n == 4) { give(&o[3], PVR_CMD_VERTEX); give(&o[2], PVR_CMD_VERTEX_EOL); } else give(&o[2], PVR_CMD_VERTEX_EOL);
}
static void strips(const Part *p, int whole) {
    const uint16_t *s = AT(p->strip_at), *e = s+p->strips; tri += p->strips;
    if (whole) ship(s, e);
    else while (s < e) {
        const uint16_t *b = s; while (!(*s & 0x8000)) s++; s++;
        int near = 0, all = s-b; for (int i = 0; i < all; i++) near += out[b[i] & 0x7fff].w < NEAR;
        if (near == all) continue;
        if (!near) { for (int i = 0; i < all; i++) give(&out[b[i] & 0x7fff], i == all-1 ? PVR_CMD_VERTEX_EOL : PVR_CMD_VERTEX); continue; }
        for (int i = 0; b+i+2 < s; i++) { const Out *x = &out[b[i] & 0x7fff], *y = &out[b[i+1] & 0x7fff], *z = &out[b[i+2] & 0x7fff]; if (x->w >= NEAR || y->w >= NEAR || z->w >= NEAR) { if (i & 1) clipped(y, x, z); else clipped(x, y, z); } }
    }
}
/* ---- how each part is drawn: worked out once */
static pvr_poly_hdr_t *heads; static uint32_t *head_of; static int lists[2] = { PVR_LIST_OP_POLY, PVR_LIST_TR_POLY };
static void compile(pvr_poly_hdr_t *h, const Part *p, int bump) {
    pvr_poly_cxt_t c; int list = bump || p->kind & BLEND ? PVR_LIST_TR_POLY : PVR_LIST_OP_POLY, t = bump ? p->bump : p->texture;
    if (t >= 0) pvr_poly_cxt_txr(&c, list, T[t].format, T[t].w, T[t].h, tex[t], PVR_FILTER_BILINEAR); else pvr_poly_cxt_col(&c, list);
    c.gen.culling = PVR_CULLING_NONE; c.gen.shading = PVR_SHADE_GOURAUD; c.gen.specular = PVR_SPECULAR_ENABLE; c.gen.fog_type = p->kind & NOFOG || bump ? PVR_FOG_DISABLE : PVR_FOG_TABLE;
    if (t >= 0) { c.txr.env = PVR_TXRENV_MODULATEALPHA; c.txr.alpha = p->kind & ALPHA ? PVR_TXRALPHA_ENABLE : PVR_TXRALPHA_DISABLE; c.txr.mipmap = p->kind & NOMIP || T[t].w != T[t].h ? PVR_MIPMAP_DISABLE : PVR_MIPMAP_ENABLE; if (p->kind & CLAMP) c.txr.uv_clamp = PVR_UVCLAMP_UV; }
    c.gen.alpha = PVR_ALPHA_ENABLE;
    if (p->kind & BLEND) { c.blend.src = PVR_BLEND_SRCALPHA; c.blend.dst = p->kind & ADD ? PVR_BLEND_ONE : PVR_BLEND_INVSRCALPHA; c.depth.write = PVR_DEPTHWRITE_DISABLE; }
    if (bump) { c.txr.alpha = PVR_TXRALPHA_ENABLE; c.txr.env = PVR_TXRENV_MODULATEALPHA; c.gen.alpha = PVR_ALPHA_DISABLE; c.blend.src = PVR_BLEND_ZERO; c.blend.dst = PVR_BLEND_SRCALPHA; c.depth.write = PVR_DEPTHWRITE_DISABLE; }
    if (p->kind & SHADED && list == PVR_LIST_OP_POLY) { c.gen.modifier_mode = PVR_MODIFIER_CHEAP_SHADOW; c.fmt.modifier = PVR_MODIFIER_ENABLE; }
    pvr_poly_compile(h, &c);
}
static const Solid *S; static int at_rest;                    /* the matrix of what stands still is loaded */
static void header(const void *h) { uint32_t *d = (void *)pvr_dr_target(dr); const uint32_t *s = h; for (int i = 0; i < 8; i++) d[i] = s[i]; pvr_dr_commit(d); }
static void solid(int i, const How *h, int list, int whole) {
    const Solid *s = &S[i]; const Part *p = AT(s->part_at); int loaded = 0;
    for (uint32_t k = 0; k < s->parts; k++, p++) {
        int tr = p->kind & BLEND;
        for (int pass = 0; pass < 2; pass++) {
            if (pass ? p->bump < 0 || list == 0 || !h->fine : (list == 0) == !!tr) continue;
            if (!loaded) { if (h->m != unit) { load(h->m, h->at, h->size); at_rest = 0; } else if (!at_rest) { load(unit, zero, 1); at_rest = 1; } loaded = 1; }
            header(&heads[(head_of[i]+k)*2+pass]); slot = head_of[i]+k; CLOCK(0) corners(p, h, pass, whole); CLOCK(1) strips(p, whole); CLOCK(2)
        }
    }
}
/* is a ball in the picture: 0 no, 1 across the glass, 2 yes, and all of it before us */
static int seen(const float *at, float r) {
    float d[3] = { at[0]-E[0], at[1]-E[1], at[2]-E[2] }, x = V3[0]*d[0]+V3[1]*d[1]+V3[2]*d[2], y = V3[3]*d[0]+V3[4]*d[1]+V3[5]*d[2], z = -(V3[6]*d[0]+V3[7]*d[1]+V3[8]*d[2]);
    if (z < -r+NEAR || fabsf(x)*FOCAL > z*320+r*646 || fabsf(y)*FOCAL > z*240+r*610) return 0;
    return z > r+NEAR ? 2 : 1;
}
/* ---- shadows: a closed solid of few faces, drawn out along the light */
static pvr_mod_hdr_t mod_in, mod_last; static float sv[2][64][4]; static pvr_modifier_vol_t held; static int holding;
static void vol_flush(int last) { if (!holding) return; if (last) header(&mod_last); header(&held); header((const char *)&held+32); mods++; holding = 0; }
static void vol_tri(const float *a, const float *b, const float *c) {
    vol_flush(0); float p = 1/a[3], q = 1/b[3], r = 1/c[3]; held.flags = PVR_CMD_VERTEX_EOL; held.ax = a[0]*p; held.ay = a[1]*p; held.az = p*DEEP; held.bx = b[0]*q; held.by = b[1]*q; held.bz = q*DEEP; held.cx = c[0]*r; held.cy = c[1]*r; held.cz = r*DEEP; holding = 1;
}
static float cap[48][4]; static int caps;
static void vol_cut(const float *a, const float *b, const float *c, int whole) {
    if (whole) { vol_tri(a, b, c); return; }
    const float *q[3] = { a, b, c }; float o[4][4]; int n = 0;
    for (int i = 0; i < 3; i++) {
        const float *s = q[i], *e = q[(i+1)%3]; if (s[3] >= NEAR) memcpy(o[n++], s, 16);
        if ((s[3] >= NEAR) != (e[3] >= NEAR)) { if (s[3] < NEAR) { const float *t = s; s = e; e = t; }      /* the same way for both the faces that share it, or a thread of light would come through */
             float k = (NEAR-s[3])/(e[3]-s[3]); o[n][0] = s[0]+(e[0]-s[0])*k; o[n][1] = s[1]+(e[1]-s[1])*k; o[n][2] = 0; o[n][3] = NEAR; if (caps < 48) memcpy(cap[caps++], o[n], 16); n++; }
    }
    if (n >= 3) vol_tri(o[0], o[1], o[2]);
    if (n == 4) vol_tri(o[0], o[2], o[3]);
}
static void shadow(const Hull *h, const float *m, const float *at, float size, float length, int whole) {
    const float (*c)[3] = AT(h->corner_at); const int16_t (*f)[8] = AT(h->face_at), (*e)[4] = AT(h->edge_at); float L[3]; static uint8_t lit[128]; const float *s = R->sun; int lamp = R->lamp[3] > 0; float P[3];
    if (lamp) { for (int i = 0; i < 3; i++) P[i] = (m[i]*(R->lamp[0]-at[0])+m[3+i]*(R->lamp[1]-at[1])+m[6+i]*(R->lamp[2]-at[2]))/size; }
    else for (int i = 0; i < 3; i++) L[i] = m[i]*s[0]+m[3+i]*s[1]+m[6+i]*s[2];
    for (uint32_t i = 0; i < h->faces; i++) { if (lamp) { const float *v = c[f[i][0]]; for (int k = 0; k < 3; k++) L[k] = P[k]-v[k]; } lit[i] = f[i][4]*L[0]+f[i][5]*L[1]+f[i][6]*L[2] > 0; }
    float dist = 1; if (lamp) { float d = 0; for (int i = 0; i < 3; i++) d += (P[i]-(&h->x)[i])*(P[i]-(&h->x)[i]); dist = fsqrt(d+1); if (dist < h->radius*1.05f) return; }
    for (int k = 0; k < 2; k++) {
        float o[3], go = k ? length : size*h->radius*.02f+1; for (int i = 0; i < 3; i++) o[i] = lamp ? at[i] : at[i]-s[i]*go; load(m, o, size); if (lamp) go /= dist*size;
        for (uint32_t i = 0; i < h->corners; i++) { float x = c[i][0], y = c[i][1], z = c[i][2], w = 1; if (lamp) { x += (x-P[0])*go; y += (y-P[1])*go; z += (z-P[2])*go; } mat_trans_nodiv(x, y, z, w); float *q = sv[k][i]; q[0] = x; q[1] = y; q[3] = w; }
    }
    header(&mod_in); caps = 0;
    for (uint32_t i = 0; i < h->faces; i++) { int k = !lit[i]; vol_cut(sv[k][f[i][0]], sv[k][f[i][1]], sv[k][f[i][2]], whole); }
    for (uint32_t i = 0; i < h->edges; i++) if (lit[e[i][2]] != lit[e[i][3]]) { float *a = sv[0][e[i][0]], *b = sv[0][e[i][1]], *p = sv[1][e[i][0]], *q = sv[1][e[i][1]]; vol_cut(a, b, q, whole); vol_cut(a, q, p, whole); }
    if (caps > 2) {         /* the glass goes through it: the hole is closed, corners in order round their middle */
        float mx = 0, my = 0, an[48]; for (int i = 0; i < caps; i++) mx += cap[i][0], my += cap[i][1]; mx /= caps; my /= caps; float mid[4] = { mx, my, 0, NEAR };
        for (int i = 0; i < caps; i++) an[i] = atan2f(cap[i][1]-my, cap[i][0]-mx);
        for (int i = 1; i < caps; i++) for (int j = i; j && an[j] < an[j-1]; j--) { float t = an[j], q[4]; an[j] = an[j-1]; an[j-1] = t; memcpy(q, cap[j], 16); memcpy(cap[j], cap[j-1], 16); memcpy(cap[j-1], q, 16); }
        for (int i = 0; i < caps; i++) vol_tri(mid, cap[i], cap[(i+1)%caps]);
    }
    vol_tri(sv[0][0], sv[0][0], sv[0][0]); vol_flush(1);         /* an empty face closes it: the emulator does not count the last one */
}
/* ---- the song: a list of what happens to the sound chip's voices, and when */
static int notes; static const Note *N; static uint32_t note_at; static const Sound *Q;
typedef struct { int on; float v, to, step; uint8_t pan; } Voice; static Voice voice[64];
static void tell(int v, int cmd, const Sound *s, int i, uint32_t freq, float vol, int pan) {
    AICA_CMDSTR_CHANNEL(b, c, h); memset(b, 0, sizeof b); c->cmd = AICA_CMD_CHAN; c->size = AICA_CMDSTR_CHANNEL_SIZE; c->cmd_id = v; h->cmd = cmd; h->vol = clampi(vol); h->pan = pan;
    if (s) { h->base = samples[i]; h->type = AICA_SM_16BIT; h->length = s->samples; h->loop = s->loop >= 0; h->loopstart = s->loop >= 0 ? s->loop : 0; h->loopend = s->samples; h->freq = freq; } snd_sh4_to_aica(b, c->size);
}
static void song(uint32_t t) {
    for (; note_at < (uint32_t)notes && N[note_at].when <= t; note_at++) {
        const Note *n = &N[note_at]; Voice *v = &voice[n->voice];
        if (n->what == 0) { v->v = n->field > 1 ? 0 : n->volume; v->to = n->volume; v->step = n->volume/(float)n->field; v->pan = n->pan; v->on = 1; tell(n->voice, AICA_CH_CMD_START, &Q[n->sound], n->sound, n->freq, v->v, v->pan); }
        else { v->to = n->volume; v->step = fabsf(v->to-v->v)/n->field; if (n->what == 2) v->on = 2; }
    }
    for (int i = 0; i < 64; i++) { Voice *v = &voice[i]; if (!v->on || v->v == v->to) continue; int was = v->v; v->v = v->v < v->to ? fminf(v->to, v->v+v->step) : fmaxf(v->to, v->v-v->step);
        if ((int)v->v != was) tell(i, AICA_CH_CMD_UPDATE | AICA_CH_UPDATE_SET_VOL, 0, 0, 0, v->v, v->pan);
        if (v->on == 2 && v->v == 0) { v->on = 0; tell(i, AICA_CH_CMD_STOP, 0, 0, 0, 0, 0); } }
}
/* ---- a picture */
static void whites(float x, float y, float w, float h, uint32_t c, pvr_poly_hdr_t *hd, float z) {
    header(hd); for (int i = 0; i < 4; i++) { Out o = { 0, (x+(i >> 1)*w)/z, (y+(~i & 1)*h)/z, 1/z, i >> 1, ~i & 1, c, 0 }; give(&o, i == 3 ? PVR_CMD_VERTEX_EOL : PVR_CMD_VERTEX); }
}
static pvr_poly_hdr_t veil, *word_head;
static void moved(const Item *q, float *m, How *h) { for (int i = 0; i < 9; i++) m[i] = q->m[i]*(1/8192.f); h->m = m; h->at = &q->x; h->size = q->size/256.f; h->arg = q->arg; h->color = q->color; }
static Row now;
/* the rows are thirty a second: between two of them, half way */
static void row(uint32_t n) {
    const uint32_t *rows = AT(H->rows); const Row *a = AT(rows[n/2]); const Item *i = (const Item *)(a+1); now = *a; memcpy(I, i, a->items*sizeof *I); R = &now; if (!(n & 1)) return;
    const Row *b = AT(rows[n/2+1]); const Item *j = (const Item *)(b+1); for (int k = 0; k < 19; k++) ((float *)&now)[k] = (((const float *)a)[k]+((const float *)b)[k])*.5f; now.over = mixc(a->over, b->over, 128); now.drift = (a->drift+b->drift)*.5f; now.shade = (a->shade+b->shade)*.5f; now.warm = mixc(a->warm, b->warm, 128); now.cold = mixc(a->cold, b->cold, 128); now.fogged = mixc(a->fogged, b->fogged, 128);
    for (int k = 0; k < 32; k++) ((uint32_t *)now.open)[k] |= ((const uint32_t *)b->open)[k];
    for (int k = 0; k < a->items; k++) if (i[k].link >= 0) { const Item *p = &i[k], *q = &j[i[k].link]; Item *o = &I[k]; o->x = (p->x+q->x)*.5f; o->y = (p->y+q->y)*.5f; o->z = (p->z+q->z)*.5f; o->arg = (p->arg+q->arg) >> 1; o->size = (p->size+q->size) >> 1; for (int e = 0; e < 9; e++) o->m[e] = (p->m[e]+q->m[e]) >> 1; if (p->color != q->color) o->color = mixc(p->color, q->color, 128); }
}
static float far_off, away[3];         /* from the light, for what stands at c */
static void from_light(const float *c) { if (R->lamp[3] > 0) { float d = 0; for (int i = 0; i < 3; i++) { away[i] = c[i]-R->lamp[i]; d += away[i]*away[i]; } d = frsqrt(d+1); far_off = 1/d; for (int i = 0; i < 3; i++) away[i] *= d; } else for (int i = 0; i < 3; i++) away[i] = -R->sun[i]; }
static void picture(uint32_t n) {
    static uint32_t before; turn += n-before == 1 || n == before ? 1 : 5; before = n;
    const Hull *G = AT(H->hull_at); const float (*still)[4] = AT(H->still_at); row(n); memcpy(V3, R->r, 36); memcpy(E, R->eye, 12); tri = cor = mods = 0; kept_n = kept_at = 0; out = room_for;
    uint32_t f = R->fogged; pvr_fog_table_color(1, (f >> 16 & 255)/255.f, (f >> 8 & 255)/255.f, (f & 255)/255.f); static float was[2]; if (was[0] != R->fog[0] || was[1] != R->fog[1]) { was[0] = R->fog[0]; was[1] = R->fog[1]; pvr_fog_table_linear(was[0]/DEEP, was[1]/DEEP); }
    pvr_set_shadow_scale(true, R->shade); How h = { unit, zero, 1, 1, 255, 0xffffffff, n*.055f, R->wind }; float m[9]; static uint8_t in[1024], ii[512], near[1024];
    float fine = R->lamp[3] > 0 ? 1050 : FINE;
    for (uint32_t i = 0; i < H->still; i++) { int k = still[i][0]; in[i] = R->open[i >> 3] >> (i & 7) & 1 ? seen(&S[k].x, S[k].radius) : 0; float x = S[k].x-E[0], y = S[k].y-E[1], z = S[k].z-E[2]; float d = x*x+y*y+z*z, w = still[i][3]+S[k].radius; near[i] = d < (fine+S[k].radius)*(fine+S[k].radius); if (still[i][3] > 0 && d > w*w) in[i] = 0; }
    for (int i = 0; i < R->items; i++) ii[i] = I[i].flags & 1 ? 0 : seen(&I[i].x, S[I[i].solid & 0x7fff].radius*I[i].size/256.f);
    at_rest = 0; pvr_scene_begin();
    for (int l = 0; l < 2; l++) {
        pvr_list_begin(lists[l]); pvr_dr_init(&dr);
        for (uint32_t i = 0; i < H->still; i++) if (in[i]) { h.fine = near[i]; if (l == 0 || near[i]) solid(still[i][0], &h, l, in[i] == 2); }
        for (int i = 0; i < R->items; i++) if (ii[i] && !(I[i].flags & 1)) { How q = h; moved(&I[i], m, &q); solid(I[i].solid, &q, l, ii[i] == 2); }
        if (l && R->word) { const Texture *w = &T[((const uint32_t *)AT(H->word_at))[R->word-1]]; whites(320-w->w/2, 410-w->h/2, w->w, w->h, 0xffffffff, &word_head[R->word-1], .30f); }
        if (l && R->over >> 24) whites(0, 0, 640, 480, R->over, &veil, .32f);
        pvr_dr_finish(); pvr_list_finish();
    }
    pvr_list_begin(PVR_LIST_OP_MOD); pvr_dr_init(&dr);
    for (uint32_t i = 0; i < H->still; i++) if (still[i][1] >= 0 && near[i]) {          /* of what stands: a ball that holds the solid and its shadow */
        const Hull *g = &G[(int)still[i][1]]; float len = still[i][2]; from_light(&g->x); if (R->lamp[3] > 0 && far_off > R->lamp[3]*1.5f+g->radius) continue; float c[3] = { g->x+away[0]*len*.5f, g->y+away[1]*len*.5f, g->z+away[2]*len*.5f }; int k = seen(c, g->radius+len*.5f); if (k) shadow(g, unit, zero, 1, len, k == 2);
    }
    for (int i = 0; i < R->items; i++) if (I[i].flags & 1) { How q; moved(&I[i], m, &q); const Hull *g = &G[I[i].solid]; float len = I[i].arg*4; from_light(&I[i].x); float c[3] = { I[i].x+away[0]*len*.5f, I[i].y+away[1]*len*.5f, I[i].z+away[2]*len*.5f }; int k = seen(c, g->radius*q.size+len*.5f); if (k) shadow(g, m, q.at, q.size, len, k == 2); }
    pvr_dr_finish(); pvr_list_finish(); pvr_scene_finish();
}
/* ---- the disc: a table, the song and its sounds, then the scenes. They go in turn to the bottom and to the top of the room,
   so that one can come in while the one before still plays */
#define FIRST 47198
typedef struct { uint32_t first, pictures, sector, bytes, picture_bytes; } Scene;
static struct { uint32_t magic, scenes, pictures, common, common_bytes, sounds, sound_at, notes, note_at; Scene s[16]; } table __attribute__((aligned(2048)));
static uint8_t *room; static int here = -1; static volatile int coming = -1, ready; static semaphore_t go;
#define WHOLE(b) (((b)+2047) & ~2047)
static void fetch(void *to, uint32_t sector, uint32_t bytes) {
    for (uint32_t n = (bytes+2047)/2048, k; n; n -= k, sector += k, to = (uint8_t *)to+k*2048) { k = n > 32 ? 32 : n; int e; while ((e = cdrom_read_sectors_ex(to, sector, k, CDROM_READ_DMA)) != ERR_OK) { printf("the disc says %d at %lu\n", e, sector); cdrom_reinit(); thd_sleep(20); } }
}
static void where(int k, uint8_t **data, uint8_t **pics) { const Scene *s = &table.s[k]; if (k & 1) { *data = room+ROOM-WHOLE(s->bytes); *pics = *data-WHOLE(s->picture_bytes); } else { *data = room; *pics = room+WHOLE(s->bytes); } }
static void *loader(void *x) { for (;;) { sem_wait(&go); uint8_t *d, *p; const Scene *s = &table.s[coming]; where(coming, &d, &p); fetch(d, FIRST+s->sector, s->bytes); fetch(p, FIRST+s->sector+(s->bytes+2047)/2048, s->picture_bytes); ready = 1; } return 0; }
static void ask_for(int k) { ready = 0; coming = k; sem_signal(&go); }
static void enter(int k) {
    if (coming >= 0) while (!ready) thd_sleep(1);
    if (coming != k) { ask_for(k); while (!ready) thd_sleep(1); }
    free(slots); free(light); static int had; for (int i = 0; i < had; i++) pvr_mem_free(tex[i]); free(tex); free(head_of); free(heads); free(word_head);
    where(k, &blob, &shelf); here = k; H = (const Head *)blob; T = AT(H->texture_at); S = AT(H->solid_at); at_rest = 0; had = H->textures;
    tex = malloc(H->textures*sizeof *tex); for (uint32_t i = 0; i < H->textures; i++) { tex[i] = pvr_mem_malloc((T[i].bytes+31) & ~31); if (!tex[i]) { printf("NO ROOM for picture %lu of scene %d\n", i, k); arch_exit(); } pvr_txr_load(shelf+T[i].at, tex[i], (T[i].bytes+31) & ~31); }
    int parts = 0; head_of = malloc(H->solids*4); for (uint32_t i = 0; i < H->solids; i++) { head_of[i] = parts; parts += S[i].parts; }
    slots = calloc(parts, sizeof *slots); uint32_t all = 0; for (uint32_t i = 0; i < H->solids; i++) { const Part *q = AT(S[i].part_at); for (uint32_t p = 0; p < S[i].parts; p++) if (q[p].kind & CARVED) { slots[head_of[i]+p].at = all; all += q[p].corners; } } light = malloc(all*8+8);
    heads = memalign(32, parts*2*32); word_head = memalign(32, H->words*32+32);
    for (uint32_t i = 0; i < H->solids; i++) { const Part *q = AT(S[i].part_at); for (uint32_t p = 0; p < S[i].parts; p++) { compile(&heads[(head_of[i]+p)*2], &q[p], 0); if (q[p].bump >= 0) compile(&heads[(head_of[i]+p)*2+1], &q[p], 1); } }
    Part w = { BLEND | NOFOG | ALPHA | NOMIP | CLAMP, -1, -1 }; compile(&veil, &w, 0); for (uint32_t i = 0; i < H->words; i++) { w.texture = ((const uint32_t *)AT(H->word_at))[i]; compile(&word_head[i], &w, 0); }
    printf("scene %d: free picture memory %lu\n", k, (unsigned long)pvr_mem_available()); if (k+1 < (int)table.scenes) ask_for(k+1); else coming = -1;
}
int main(void) {
    talk.at = (uint32_t)&talk; vid_set_mode(DM_640x480, PM_RGB565);
    pvr_init_params_t p = { { PVR_BINSIZE_32, PVR_BINSIZE_16, PVR_BINSIZE_32, PVR_BINSIZE_0, PVR_BINSIZE_0 }, 1152*1024, 0, 0, 0, 1, 0 }; pvr_init(&p); pvr_set_bg_color(0, 0, 0);
    for (int i = 0; i < 4096; i++) room_for[i].flags = PVR_CMD_VERTEX;
    for (int i = 0; i < 8192; i++) kept[i].flags = PVR_CMD_VERTEX;
    for (int i = 0; i < 256; i++) byte_of[i] = (int8_t)i/127.f;
    for (int i = 0; i < 66; i++) side_of[i] = sqrtf(fmaxf(0, 1-i*i/4096.f));
    for (int i = 0; i < 65; i++) shine_of[i] = powf(i/64.f, 28)*.8f;
    pvr_mod_compile(&mod_in, PVR_LIST_OP_MOD, PVR_MODIFIER_OTHER_POLY, PVR_CULLING_NONE); pvr_mod_compile(&mod_last, PVR_LIST_OP_MOD, PVR_MODIFIER_INCLUDE_LAST_POLY, PVR_CULLING_NONE);
    room = memalign(2048, ROOM); if (!room) { printf("NO ROOM\n"); return 1; }
    fetch(&table, FIRST, 2048); fetch(room, FIRST+table.common, table.common_bytes); snd_init(); notes = table.notes; Q = malloc(table.sounds*sizeof *Q); memcpy((void *)Q, room+table.sound_at, table.sounds*sizeof *Q); N = malloc(notes*sizeof *N); memcpy((void *)N, room+table.note_at, notes*sizeof *N);
    for (uint32_t i = 0; i < table.sounds; i++) { samples[i] = snd_mem_malloc((Q[i].bytes+31) & ~31); spu_memload(samples[i], room+Q[i].at, (Q[i].bytes+31) & ~31); }
    sem_init(&go, 0); kthread_t *t = thd_create(1, loader, 0); thd_set_prio(t, PRIO_DEFAULT+1); enter(0);
    uint32_t n = 0, start = 0; pvr_wait_ready(); vid_waitvbl(); start = pvr_get_vbl_count();
    for (;;) {
        /* the outside may stop the clock at a picture */
        if (talk.ask) n = talk.ask-1;
        else { uint32_t t = pvr_get_vbl_count()-start; if (t > n+1) talk.late += t-n-1; song(t); n = t; }
        if (n >= table.pictures) n = table.pictures-1;
        int k = 0; while (k+1 < (int)table.scenes && table.s[k+1].first <= n) k++;
        if (k != here) enter(k);
        uint64_t a = timer_us_gettime64(); picture(n-table.s[k].first); uint64_t b = timer_us_gettime64(); talk.busy = b-a; talk.corners = cor; talk.faces = tri; talk.mods = mods;
        pvr_wait_ready(); talk.wait = timer_us_gettime64()-b; pvr_stats_t st; pvr_get_stats(&st); talk.vertex_bytes = st.vtx_buffer_used;
#ifdef CLOCKS
        talk.vertex_bytes = clk[1]/1000; talk.late = clk[2]/1000; clk[1] = clk[2] = 0;
#endif
        talk.now = n+1;
    }
}
