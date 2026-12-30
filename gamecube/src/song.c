/* The song: every voice is mixed here, 32000 times a second, whenever the audio DMA asks for the next piece. */
#include <gccore.h>
#include <ogc/lwp_watchdog.h>
#include <string.h>
#include <math.h>
typedef struct { u32 at, many; s32 loop; } Sound;
typedef struct { u32 when; u8 what, voice, sound, volume, pan, pad; u16 field; u32 freq; } Note;
typedef struct { const s16 *s; u32 i, frac, step, end, loop; int on; float v, to, by; int pan; } Voice;
extern const u32 song[];
#define MANY 48
#define PIECE 512
#define ECHO 8192
static Voice voice[MANY]; static s16 out[3][PIECE*2] __attribute__((aligned(32))); static s32 mix[PIECE*2]; static float echo[2][ECHO]; static u32 echo_at; static float low[2], low2[2];
static u32 at, tick, left; static int turn; volatile u32 song_go, song_tick, song_want, song_busy; volatile float song_muffle;
static void beat(void) {
    const Sound *S = (const Sound *)((const u8 *)song+song[1]); const Note *N = (const Note *)((const u8 *)song+song[3]);
    for (; at < song[2] && N[at].when <= tick; at++) {
        const Note *n = &N[at]; Voice *q = &voice[n->voice]; float full = n->volume*256.f/255;
        if (n->what == 0) {
            const Sound *s = &S[n->sound]; q->s = (const s16 *)((const u8 *)song+s->at); q->i = q->frac = 0; q->step = n->freq; q->end = s->many; q->loop = s->loop > 0 ? s->loop : 0;
            q->v = n->field > 1 ? 0 : full; q->to = full; q->by = full/n->field; q->pan = n->pan; q->on = 1;
        } else { q->to = full; q->by = fabsf(q->to-q->v)/n->field; if (n->what == 2) q->on = 2; }
    }
    for (int i = 0; i < MANY; i++) { Voice *q = &voice[i]; if (!q->on) continue; if (q->v < q->to) q->v = fminf(q->to, q->v+q->by); else if (q->v > q->to) q->v = fmaxf(q->to, q->v-q->by); if (q->on == 2 && q->v <= 0) q->on = 0; }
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
static void piece(void) {
    AUDIO_InitDMA((u32)out[turn], sizeof out[0]); turn = (turn+1)%3; u64 t0 = gettime(); s16 *o = out[turn];
    memset(mix, 0, sizeof mix);
    if (song_go == 1) { memset(voice, 0, sizeof voice); memset(echo, 0, sizeof echo); at = tick = left = 0; song_tick = 0; song_go = 2; }
    if (song_go == 2) for (int n = 0; n < PIECE;) {
        if (!left) { beat(); int off = (int)(tick-song_want); left = 534+(off > 3 ? 3 : off < -1 ? -3 : 0); }          /* a television picture lasts 533.9 samples */
        int m = PIECE-n < (int)left ? PIECE-n : (int)left; some(mix+n*2, m); n += m; left -= m;
    }
    float c = 1-song_muffle*.93f, k = 1/256.f*.50f;
    for (int i = 0; i < PIECE; i++) for (int e = 0; e < 2; e++) {
        float x = mix[i*2+e]*k; low[e] += (x-low[e])*c; low2[e] += (low[e]-low2[e])*c; x = low2[e]; u32 p = echo_at+i; float *E = echo[e], y = E[(p-(e ? 7103 : 6421)) & (ECHO-1)]*.5f+echo[!e][(p-(e ? 3907 : 4513)) & (ECHO-1)]*.38f;
        E[p & (ECHO-1)] = x*.34f+y*.62f; x += y*.75f; x = x > 24000 ? 24000+(x-24000)*.25f : x < -24000 ? -24000+(x+24000)*.25f : x; o[i*2+e] = x > 32767 ? 32767 : x < -32768 ? -32768 : x;
    }
    echo_at += PIECE; DCFlushRange(o, sizeof out[0]); song_busy = ticks_to_microsecs(gettime()-t0);
}
void song_start(void) { AUDIO_Init(0); AUDIO_SetDSPSampleRate(AI_SAMPLERATE_32KHZ); DCFlushRange(out, sizeof out); AUDIO_RegisterDMACallback(piece); AUDIO_InitDMA((u32)out[0], sizeof out[0]); AUDIO_StartDMA(); }
