/* Three square waves and a noise, one step a television frame. */
#include "engine.h"
#include "song.h"
static u8 tickn, step, bar, v0, v1, v2, v3, style, held, kick, arp; static const u8 *chord, *lead; static u16 pbass, plead;
static u8 av, bv, past[4]; static u16 ap, bp;
__sfr __at 0x50 AYR; __sfr __at 0x51 AYD;
static void ayw(u8 r, u8 v) { AYR = r; AYD = v; }
void music_more(void) { u8 i; for (i = 0; i < 14; i++) ayw(i, 0); ayw(7, 0x38); av = bv = 0; }
static void freq(u8 ch, u16 p) { SND = 0x80 | ch << 5 | (p & 15); SND = p >> 4; }
void music(void) {
	if (!tickn) {
		if (!step) {
			u8 b = song[(u8)(bar << 1)], l = song[(u8)(bar << 1) + 1];
			style = b & 15; chord = chords + (b >> 4) * 5; held = b >> 4; lead = l == 255 ? 0 : leads + ((u16)l << 4);
			if (bar < BARS - 1) bar++;
		}
		/* bass, and the drum that begins it */
		{ u8 hit;
		if (style == 3) hit = step == 0 || step == 8; else if (style >= 4 && style < 6) hit = !(step & 1); else if (style == 6) hit = bar == BARS - 3 && !step; else hit = !(step & 3) || step == 10;
		if (hit) { pbass = notes[((step & 2) && style >= 4) || ((step & 4) && style < 3) ? octave[held] : chord[0]]; v0 = 2; kick = (step & 7) == 0 && style != 3 ? 4 : 0; }
		if (style < 3 || style == 4) v1 = 5; else if (!(step & 7) && style != 6) v1 = 6;
		if (style == 6) { if (v1 > 4 && !step && bar == BARS - 3) v1 = 4; }
		if (lead && lead[step]) { plead = notes[lead[step]]; v2 = 1; }
		if (style != 1 && style != 3 && style != 6) { if ((step & 7) == 4) { SND = 0xE5; v3 = 2; } else if (!(step & 1)) { SND = 0xE4; v3 = 9; } }
		}
	} else {
		if (tickn == 4) { if (v0 < 15) v0++; if (v2 < 13 && ((step & 1) || style < 3)) v2++; if ((style < 3 || style == 4) && v1 < 15) v1 += 2; else if ((step & 3) == 3 && v1 < 15) v1++; }
		if ((tickn & 1) && v3 < 15) v3 += v3 < 8 ? 3 : 2; if (v3 > 15) v3 = 15;
	}
	/* the arpeggio: a note a sixteenth, or a whole chord by turning fast */
	arp++;
	if (style < 3 || style == 4) { if (!tickn) freq(1, notes[chord[1 + (step & 3)]]); }
	else if (!(arp & 1)) freq(1, notes[chord[1 + ((arp >> 1) & 3)]]);
	if (kick) { freq(0, 1023 - (kick << 7)); kick--; } else freq(0, pbass);
	freq(2, plead + (tickn >= 4 && !(step & 1) ? (tickn & 2 ? 1 : 0) : 0));
	SND = 0x90 | v0; SND = 0xB0 | (v1 > 15 ? 15 : v1); SND = 0xD0 | v2; SND = 0xF0 | v3;
	if (ay) {
		/* the module's voices: the lead's echo, a held note of the chord, the bass an octave below */
		if (!tickn) { u8 n = past[step & 3]; if (n) { bp = notes[n]; bv = 9; } past[step & 3] = lead ? lead[step] : 0; if (!(step & 7)) { ap = notes[chord[1 + (step >> 3)]]; av = 3; } }
		else if (tickn == 4) { if (bv && (step & 1)) bv--; if (av < 8 && !(step & 1)) av++; }
		{ u16 p = bp + 1; ayw(0, (u8)p); ayw(1, p >> 8); p = ap; if (step & 2) p++; ayw(2, (u8)p); ayw(3, p >> 8); p = pbass << 1; ayw(4, (u8)p); ayw(5, p >> 8); }
		ayw(8, bv); ayw(9, style == 6 ? 10 : av); ayw(10, v0 < 12 ? 11 - (v0 >> 1) : 0);
	}
	if (++tickn == 8) { tickn = 0; step = (step + 1) & 15; }
}
void music_start(void) { v0 = v1 = v2 = v3 = 15; bar = step = tickn = 0; plead = pbass = 1; clock = 0; }
void music_at(u8 b) { bar = b; }
