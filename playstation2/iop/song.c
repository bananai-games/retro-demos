/* The song, played by the PS2's other processor by itself: every sixtieth of a second it starts and fades the SPU2's voices.
   What it needs (gen/song2.py) is already in its memory; where, it is told when it is loaded. */
#include <types.h>
#include <irx.h>
#include <loadcore.h>
#include <intrman.h>
#include <vblank.h>
#include <thbase.h>
#include <thevent.h>
#include <libsd.h>
#include <sysclib.h>
unsigned long strtoul(const char *, char **, int);
IRX_ID("song", 1, 0);
typedef struct { u32 at, bytes, rate; } Sound;
typedef struct { u32 when; u8 what, voice, sound, volume, pan, pad; u16 field; u32 freq; } Note;
typedef struct { volatile u32 go; volatile u32 now; u32 sounds, sound_at, notes, note_at, data, bytes; } Head;
typedef struct { int on, v, to, step, pan; } Voice;
static Voice voice[48]; static Head *H; static u32 at;
#define OF(v) (((v) < 24 ? 0 : 1) | ((v)%24) << 1)
static void loud(int v) { Voice *q = &voice[v]; int k = q->v >> 4, r = q->pan, l = 255-r; l = l > 127 ? 255 : l*2; r = r > 127 ? 255 : r*2; sceSdSetParam(OF(v) | SD_VPARAM_VOLL, k*l/255); sceSdSetParam(OF(v) | SD_VPARAM_VOLR, k*r/255); }
static void beat(void) {
    const Sound *S = (const Sound *)((u8 *)H+H->sound_at); const Note *N = (const Note *)((u8 *)H+H->note_at); u32 on[2] = { 0, 0 }, off[2] = { 0, 0 }; u32 t = H->now;
    for (; at < H->notes && N[at].when <= t; at++) {
        const Note *n = &N[at]; Voice *q = &voice[n->voice]; int full = n->volume*0x3fff/255*16;
        if (n->what == 0) {
            q->v = n->field > 1 ? 0 : full; q->to = full; q->step = full/n->field+1; q->pan = n->pan; q->on = 1; loud(n->voice);
            sceSdSetParam(OF(n->voice) | SD_VPARAM_PITCH, n->freq); sceSdSetAddr(OF(n->voice) | SD_VADDR_SSA, 0x5010+S[n->sound].at); on[n->voice/24] |= 1 << n->voice%24;
        } else { q->to = full; q->step = (q->to > q->v ? q->to-q->v : q->v-q->to)/n->field+1; if (n->what == 2) q->on = 2; }
    }
    for (int i = 0; i < 48; i++) { Voice *q = &voice[i]; if (!q->on || q->v == q->to) continue; q->v = q->v < q->to ? (q->v+q->step > q->to ? q->to : q->v+q->step) : (q->v-q->step < q->to ? q->to : q->v-q->step); loud(i); if (q->on == 2 && !q->v) { q->on = 0; off[i/24] |= 1 << i%24; } }
    for (int c = 0; c < 2; c++) { if (off[c]) sceSdSetSwitch(c | SD_SWITCH_KOFF, off[c]); if (on[c]) sceSdSetSwitch(c | SD_SWITCH_KON, on[c]); }
    H->now = t+1;
}
static void hush(void) { sceSdSetSwitch(0 | SD_SWITCH_KOFF, 0xffffff); sceSdSetSwitch(1 | SD_SWITCH_KOFF, 0xffffff); for (int i = 0; i < 48; i++) voice[i].on = 0; at = 0; H->now = 0; }
static void player(void *x) {
    sceSdInit(0);
    for (int c = 0; c < 2; c++) {
        sceSdEffectAttr e = { c, SD_EFFECT_MODE_HALL | SD_EFFECT_MODE_CLEAR, 0x2400, 0x2400, 0, 0 }; sceSdSetAddr(c | SD_ADDR_EEA, 0x1dffff+c*0x20000); sceSdSetEffectAttr(c, &e); sceSdSetCoreAttr(c | SD_CORE_EFFECT_ENABLE, 1);
        sceSdSetParam(c | SD_PARAM_EVOLL, 0x2000); sceSdSetParam(c | SD_PARAM_EVOLR, 0x2000); sceSdSetParam(c | SD_PARAM_MVOLL, 0x3fff); sceSdSetParam(c | SD_PARAM_MVOLR, 0x3fff); sceSdSetParam(c | SD_PARAM_AVOLL, 0x7fff); sceSdSetParam(c | SD_PARAM_AVOLR, 0x7fff);
        sceSdSetParam(c | SD_PARAM_MMIX, 0xfff); for (int s = 0; s < 4; s++) sceSdSetSwitch(c | (SD_SWITCH_VMIXL+(s << 8)), 0xffffff);
    }
    for (int v = 0; v < 48; v++) { sceSdSetParam(OF(v) | SD_VPARAM_ADSR1, 0x000f); sceSdSetParam(OF(v) | SD_VPARAM_ADSR2, 0x1fc0); }
    sceSdVoiceTrans(0, SD_TRANS_WRITE | SD_TRANS_MODE_DMA, (u8 *)H+H->data, (u32 *)0x5010, H->bytes); sceSdVoiceTransStatus(0, 1); H->now = 0; H->go = 2;
    for (;;) {
        WaitVblankStart(); if (H->go == 1) { hush(); H->go = 2; }
        if (H->go == 4) { hush(); H->go = 3; }          /* from the beginning */
        if (H->go == 3) beat();
    }
}
int _start(int argc, char **argv) {
    if (argc < 2) return MODULE_NO_RESIDENT_END;
    H = (Head *)strtoul(argv[1], 0, 16);
    iop_thread_t t = { TH_C, 0, player, 0x1000, 30 }; int i = CreateThread(&t); if (i < 0) return MODULE_NO_RESIDENT_END; StartThread(i, 0); return MODULE_RESIDENT_END;
}
