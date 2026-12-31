/* The song: every voice is mixed here, 48000 times a second, and left where the sound chip fetches it. */
#include "xbox.h"
typedef struct { u32 at, many; s32 loop; } Sound;
typedef struct { u32 when; u8 what, voice, sound, volume, pan, pad; u16 field; u32 freq; } Note;
typedef struct { const s16 *s; u32 i, frac, step, end, loop; int on; float v, to, by; int pan; } Voice;
#define MANY 48
#define PIECE 256
#define RING 16
#define ECHO 16384
static Voice voice[MANY]; static s16 ring[RING][PIECE*2] __attribute__((aligned(16))); static u32 table[32][2] __attribute__((aligned(16))); static s32 mix[1024*2]; static float echo[2][ECHO]; static u32 echo_at;
static const u32 *song; static u32 at, tick, left, put, part; volatile u32 song_go, song_tick, song_want; volatile float song_muffle; static float low[2][2], dull;
static void beat(void) {
    const Sound *S = (const Sound *)((const u8 *)song+song[1]); const Note *N = (const Note *)((const u8 *)song+song[3]);
    for (; at < song[2] && N[at].when <= tick; at++) {
        const Note *n = &N[at]; Voice *q = &voice[n->voice]; float full = n->volume*256.f/255;
        if (n->what == 0) {
            const Sound *s = &S[n->sound]; q->s = (const s16 *)((const u8 *)song+s->at); q->i = q->frac = 0; q->step = n->freq; q->end = s->many; q->loop = s->loop > 0 ? s->loop : 0;
            q->v = n->field > 1 ? 0 : full; q->to = full; q->by = full/n->field; q->pan = n->pan; q->on = 1;
        } else { q->to = full; q->by = absf(q->to-q->v)/n->field; if (n->what == 2) q->on = 2; }
    }
    for (int i = 0; i < MANY; i++) { Voice *q = &voice[i]; if (!q->on) continue; if (q->v < q->to) { q->v += q->by; if (q->v > q->to) q->v = q->to; } else if (q->v > q->to) { q->v -= q->by; if (q->v < q->to) q->v = q->to; } if (q->on == 2 && q->v <= 0) q->on = 0; }
    tick++; song_tick = tick;
}
static void some(s32 *o, int n) {
    for (int i = 0; i < MANY; i++) {
        Voice *q = &voice[i]; if (!q->on) continue;
        int r = q->pan, l = 255-r; l = l > 127 ? 255 : l*2; r = r > 127 ? 255 : r*2; int vl = q->v*l/255, vr = q->v*r/255; const s16 *s = q->s; u32 k = q->i, f = q->frac, step = q->step, end = q->end-1; s32 *w = o;
        for (int j = n; j--; w += 2) {
            if (k >= end) { if (!q->loop) { q->on = 0; break; } k -= q->loop; }
            int a = s[k]; a += (s[k+1]-a)*(int)(f >> 2) >> 14; w[0] += a*vl; w[1] += a*vr; f += step; k += f >> 16; f &= 65535;
        }
        q->i = k; q->frac = f;
    }
}
void song_piece(s16 *o, int many) {
    memset(mix, 0, many*8);
    if (song_go == 1) { memset(voice, 0, sizeof voice); memset(echo, 0, sizeof echo); at = tick = left = part = 0; song_tick = 0; song_go = 2; }
    if (song_go == 2) for (int n = 0; n < many;) {
        if (!left) { beat(); int off = (int)(tick-song_want); part += 4; left = 800+(part >= 5 ? (part -= 5, 1) : 0)+(off > 5 ? 4 : off < 1 ? -4 : 0); }      /* a television picture lasts 800.8 samples */
        int m = many-n < (int)left ? many-n : (int)left; some(mix+n*2, m); n += m; left -= m;
    }
    dull += (song_muffle-dull)*.15f; float open = 1-.965f*dull;       /* under water the high notes do not arrive */
    for (int i = 0; i < many; i++) for (int e = 0; e < 2; e++) {
        float x = mix[i*2+e]*(.5f/256); u32 p = echo_at+i; float *E = echo[e], y = E[(p-(e ? 10655 : 9632)) & (ECHO-1)]*.5f+echo[!e][(p-(e ? 5861 : 6770)) & (ECHO-1)]*.38f;
        E[p & (ECHO-1)] = x*.34f+y*.62f+1e-15f; x += y*.75f; x = x > 24000 ? 24000+(x-24000)*.25f : x < -24000 ? -24000+(x+24000)*.25f : x; low[e][0] += (x-low[e][0])*open; low[e][1] += (low[e][0]-low[e][1])*open; x = low[e][1]*(1+.5f*dull); o[i*2+e] = x > 32767 ? 32767 : x < -32768 ? -32768 : x;
    }
    echo_at += many;
}
#define ACI 0xfec00000
void song_more(void) {          /* as many pieces as there is room for */
    u32 now = R8(ACI+0x114) & 31;
    while (((put-now) & 31) < 10) { song_piece(ring[put % RING], PIECE); R8(ACI+0x115) = put & 31; put = (put+1) & 31; }
}
void song_start(const u32 *s) {
    song = s; for (int i = 0; i < 32; i++) table[i][0] = (u32)ring[i % RING], table[i][1] = PIECE*2;
    R32(ACI+0x12c) = 2; R16(ACI+0) = 0; R16(ACI+2) = 0; R16(ACI+0x18) = 0; R8(ACI+0x11b) = 2; while (R8(ACI+0x11b) & 2); R32(ACI+0x110) = (u32)table; put = 1; R8(ACI+0x115) = 0; song_more(); R8(ACI+0x11b) = 1;
}
