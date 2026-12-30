/* Reads the disc while the demo plays: a ring holds a few seconds of rows, and the next scene comes in while this one ends. */
#include <gccore.h>
#include <malloc.h>
#include <string.h>
#include "disc.h"
#define DATA 0x100000
static volatile u32 *const DI = (u32 *)0xcc006000;
const List *list; u8 *shared, *pack[2]; volatile u32 disc_waits; static u8 *ring; static int in_pack[2] = { -1, -1 }, in_ring[BLOCKS]; static u32 part;
static struct { int busy, what, which; void *to; u32 at, n; } now;
static void order(void) { DI[0] = 0x54; DI[2] = 0xa8000000; DI[3] = now.at >> 2; DI[4] = now.n; DI[5] = (u32)now.to & 0x1fffffff; DI[6] = now.n; DI[7] = 3; }
static void ask(int what, int which, void *to, u32 at, u32 n) { now.busy = 1; now.what = what; now.which = which; now.to = to; now.at = at; now.n = n; DCInvalidateRange(to, n); order(); }
static int done(void) {         /* 1: nothing is being read; one that went wrong is asked for again */
    if (!now.busy) return 1;
    if (DI[7] & 1) return 0;
    if (DI[0] & 4) { order(); return 0; }
    DCInvalidateRange(now.to, now.n); now.busy = 0;
    if (now.what == 1) { part += now.n; if (part >= list->scene[now.which].bytes) in_pack[now.which & 1] = now.which, part = 0; }
    if (now.what == 2) in_ring[now.which % BLOCKS] = now.which;
    return 1;
}
static void all(void *to, u32 at, u32 n) { for (u32 i = 0; i < n; i += BLOCK) { ask(0, 0, (u8 *)to+i, DATA+at+i, n-i < BLOCK ? n-i : BLOCK); while (!done()); } }
int scene_of(int row) { int s = 0; while (s+1 < (int)list->scenes && row >= (int)list->scene[s+1].row) s++; return s; }
static int of_block(int b) { int s = 0; while (s+1 < (int)list->scenes && b >= (int)list->scene[s+1].block) s++; return s; }
void disc_goes_on(int row) {
    if (!done()) return;
    int b = list->row_at[row]/BLOCK, here = scene_of(row); static int doing = -1;
    for (int i = 0; i < BLOCKS && b+i < (int)list->blocks; i++) {
        int s = of_block(b+i); if (s > here+1) return;
        if (in_pack[s & 1] != s) { if (doing != s) doing = s, part = 0; in_pack[s & 1] = -1; u32 n = list->scene[s].bytes-part; ask(1, s, pack[s & 1]+part, DATA+list->scene[s].at+part, n < BLOCK ? n : BLOCK); return; }
        if (in_ring[(b+i) % BLOCKS] != b+i) { ask(2, b+i, ring+(b+i) % BLOCKS*BLOCK, DATA+list->scene[s].rows_at+(b+i-list->scene[s].block)*BLOCK, BLOCK); return; }
    }
}
const void *row_of(int n) {
    u32 at = list->row_at[n]; int b = at/BLOCK, s = scene_of(n), waited = 0;
    while (in_pack[s & 1] != s || in_ring[b % BLOCKS] != b) { waited = 1; disc_goes_on(n); }
    disc_waits += waited; return ring+(b % BLOCKS)*BLOCK+at % BLOCK;
}
void disc_start(void) {
    u8 *a = memalign(32, 2048); all(a, 0, 2048); u32 n = (sizeof(List)+((const List *)a)->rows*4+31) & ~31; free(a); a = memalign(32, n); all(a, 0, n); list = (const List *)a;
    shared = memalign(32, list->shared_bytes); all(shared, list->shared, list->shared_bytes); u32 most = 0; for (int i = 0; i < (int)list->scenes; i++) if (list->scene[i].bytes > most) most = list->scene[i].bytes;
    ring = memalign(32, BLOCK*BLOCKS); for (int i = 0; i < 2; i++) pack[i] = memalign(32, most); for (int i = 0; i < BLOCKS; i++) in_ring[i] = -1;
}
