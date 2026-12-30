/* The demo's engine. Everything it shows was directed beforehand (gen/stage.py): for each picture, thirty a second, a
row says where the eye is and lists the solids, each with its place. The RSP turns, lights and clips them, the RDP
draws them; the CPU reads the rows from the cartridge, mixes two poses where a solid bends, and plays the song. */
#include <libdragon.h>
#include <math.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef int16_t s16; typedef uint32_t u32;
enum { SKIN, GRAIN, PLAIN, LIGHT, SHINE, WATER, GLOW, CHROME, LAMP, GLASS, VEIL };	/* how a part is drawn: with a skin of 16 colours; with a grain over its own colours; those only; the sky, unlit; a mirror over what is there; water; a picture that blends; a mirror and nothing else; its own light; lit and seen through; unlit, seen through as much as each corner says */
typedef struct { s16 pos[3]; u16 nrm; u32 rgba; s16 st[2]; } Corner;
typedef struct { u8 kind, fmt; u16 wide, high, batches; u32 tex, pal, batch; } Part;	/* offsets in the solids' data */
typedef struct { u16 first; u8 corners, faces; u32 face; } Batch;
typedef struct { u16 corners, parts; u32 corner, other, part; } Solid;			/* other: a second pose, or 0 */
typedef struct { u16 solid; u8 arg, more; u32 rgba; float at[3]; s16 turn[9], size; } Item;	/* more: 1 if it is seen in a mirror, turned inside out; arg: how far to the second pose; or how far the water has run */
typedef struct { float eye[3], look[9], fog[2], sun[3]; u32 fogged, warm, cold, veil; u16 n, word; } Row;
typedef struct { u32 solids, solids_n, rows, rows_n, words, words_n, sounds, sounds_n, song, song_n, pcm, pcm_n; } Pack;
typedef struct { u32 at, len, loop; float rate; } Sound;
typedef struct { u16 when; u8 voice, sound; float freq; u8 left, right; u16 slow; } Note;	/* sound 255: only the loudness goes elsewhere, in so many samples /16 */
typedef struct { mgfx_fog_t fog; mgfx_lighting_t light; mgfx_texturing_t tex; } Uniforms;
/* For who looks at us from outside (shoot.py): asked for a picture we draw that one and wait. */
typedef struct { u8 magic[16]; volatile u32 ask, ready, where, sound; u32 self; volatile u32 many, late, shown, spent[8]; } Link;
enum { MOST = 160, VOICES = 28, RATE = 32000, ECHO = 11200, WIDE = 320, HIGH = 240 };
extern pi_addr_t rompak_search_ext(const char *ext, size_t *size);
static Pack pack; static pi_addr_t rom; static u8 *data; static u32 *rows; static rspq_block_t ***block; static Link *link_; static volatile u32 beat;
static mg_pipeline_t *pipe, *mirror; static const mg_uniform_t *of[2][4]; static waveform_t *wave; static const Note *song; static s16 (*echo)[2];
static Corner *bent[3]; static u32 bent_n; static const color_t WHITE = { 255, 255, 255, 255 };
static void on_blank(void) { beat++; }
static void *bring(u32 at, u32 n) { void *p = malloc_uncached_aligned(16, (n + 15) & ~15); u32 k; for (k = 0; k < n; k += 0x10000) { u32 m = n - k > 0x10000 ? 0x10000 : n - k; dma_read((char *)p + k, rom + at + k, (m + 1) & ~1); } return p; }
static mg_pipeline_t *pipeline(int features, int which)
{
	static mg_vertex_attribute_t a[] = { { MGFX_ATTRIBUTE_POSITION, offsetof(Corner, pos) }, { MGFX_ATTRIBUTE_NORMAL, offsetof(Corner, nrm) }, { MGFX_ATTRIBUTE_COLOR, offsetof(Corner, rgba) }, { MGFX_ATTRIBUTE_TEXCOORD, offsetof(Corner, st) } }; int i;
	mg_pipeline_t *p = mg_pipeline_create(&(mg_pipeline_parms_t){ .vertex_shader_ucode = mgfx_get_shader_ucode(features), .vertex_layout = { sizeof(Corner), features ? 3 : 4, a } });
	for (i = 0; i < 4; i++) of[which][i] = mg_pipeline_get_uniform(p, i);
	return p;
}
/* A solid's part as the RSP will read it, written once: its picture, its corners by the handful, its faces. */
static rspq_block_t *record(const Part *p)
{
	const Batch *b = (const Batch *)(data + p->batch); int i, k;
	rspq_block_begin();
	if (p->tex)
	{
		surface_t s = surface_make_linear(data + p->tex, p->fmt, p->wide, p->high); int loop = p->kind == GRAIN || p->kind == WATER;
		if (p->pal) rdpq_tex_upload_tlut((u16 *)(data + p->pal), 0, 16);
		rdpq_tex_upload(TILE0, &s, loop ? &(rdpq_texparms_t){ .s.repeats = REPEAT_INFINITE, .t.repeats = REPEAT_INFINITE } : 0);
	}
	mg_draw_begin();
	for (i = 0; i < p->batches; i++, b++)
	{
		const u8 *f = data + b->face; mg_load_vertices(b->first, 0, b->corners);
		for (k = 0; k < b->faces; k++, f += 3) mg_draw_triangle(f[0], f[1], f[2]);
	}
	mg_draw_end(); return rspq_block_end();
}
static void mode(int kind, int inside)
{
	mg_pipeline_bind(kind == SHINE || kind == CHROME ? mirror : pipe); mg_set_geometry_flags(MG_GEOMETRY_FLAGS_Z_ENABLED | MG_GEOMETRY_FLAGS_SHADE_ENABLED | (kind == PLAIN || kind == LIGHT || kind >= LAMP ? 0 : MG_GEOMETRY_FLAGS_TEX_ENABLED));
	mg_set_culling(&(mg_culling_parms_t){ kind == GLOW || kind == WATER || kind == LIGHT || kind == VEIL ? MG_CULL_MODE_NONE : MG_CULL_MODE_BACK, inside ? MG_FRONT_FACE_CLOCKWISE : MG_FRONT_FACE_COUNTER_CLOCKWISE });
	rdpq_mode_begin(); rdpq_set_mode_standard(); rdpq_mode_persp(true); rdpq_mode_filter(FILTER_BILINEAR); rdpq_mode_antialias(AA_STANDARD);
	switch (kind)
	{
		case SKIN: rdpq_mode_tlut(TLUT_RGBA16); /* and */
		case GRAIN: rdpq_mode_combiner(RDPQ_COMBINER_TEX_SHADE); rdpq_mode_fog(RDPQ_FOG_STANDARD); rdpq_mode_zbuf(true, true); break;
		case PLAIN: rdpq_mode_combiner(RDPQ_COMBINER_SHADE); rdpq_mode_fog(RDPQ_FOG_STANDARD); rdpq_mode_zbuf(true, true); break;
		case LIGHT: rdpq_mode_combiner(RDPQ_COMBINER1((SHADE, 0, PRIM, 0), (0, 0, 0, 1))); rdpq_mode_antialias(AA_NONE); rdpq_mode_zbuf(false, false); break;
		case SHINE: rdpq_mode_combiner(RDPQ_COMBINER1((0, 0, 0, PRIM), (TEX0, 0, PRIM, 0))); rdpq_mode_blender(RDPQ_BLENDER_MULTIPLY); rdpq_mode_zbuf(true, false); rdpq_mode_zmode(ZMODE_DECAL); break;
		case WATER: rdpq_mode_combiner(RDPQ_COMBINER1((1, SHADE, TEX0, SHADE), (TEX0, 0, SHADE, 0))); rdpq_mode_blender(RDPQ_BLENDER_MULTIPLY); rdpq_mode_zbuf(true, false); break;
		case CHROME: rdpq_mode_combiner(RDPQ_COMBINER1((TEX0, 0, PRIM, 0), (0, 0, 0, 1))); rdpq_mode_zbuf(true, true); break;
		case LAMP: rdpq_mode_combiner(RDPQ_COMBINER1((SHADE, 0, PRIM, 0), (0, 0, 0, 1))); rdpq_mode_zbuf(true, true); break;
		case GLASS: rdpq_mode_combiner(RDPQ_COMBINER1((0, 0, 0, SHADE), (0, 0, 0, PRIM))); rdpq_mode_blender(RDPQ_BLENDER_MULTIPLY); rdpq_mode_zbuf(true, false); break;
		case VEIL: rdpq_mode_combiner(RDPQ_COMBINER1((SHADE, 0, PRIM, 0), (SHADE, 0, PRIM, 0))); rdpq_mode_blender(RDPQ_BLENDER_MULTIPLY); rdpq_mode_zbuf(true, false); break;
		case GLOW: rdpq_mode_combiner(RDPQ_COMBINER1((0, 0, 0, PRIM), (TEX0, 0, PRIM, 0))); rdpq_mode_blender(RDPQ_BLENDER_MULTIPLY); rdpq_mode_zbuf(true, false); break;
	}
	rdpq_mode_end();
}
enum { ENV = 32 };	/* the mirror's picture is 32 texels wide, in eighths of the kit's 256 */
static color_t col(u32 c) { return color_from_packed32(c); }
/* Between two numbers with a sign, of few bits; half: the sign's bit. */
static int mix(int a, int b, int k, int half) { return (((a ^ half) * (256 - k) + (b ^ half) * k) >> 8) ^ half; }
/* Half way between two poses. */
static Corner *bend(const Solid *s, int k, Corner *o)
{
	const Corner *a = (const Corner *)(data + s->corner), *b = (const Corner *)(data + s->other); int i, j; Corner *first = o;
	a = CachedAddr(a); b = CachedAddr(b);
	for (i = s->corners; i; i--, a++, b++, o++)
	{
		s16 p[4]; for (j = 0; j < 3; j++) p[j] = a->pos[j] + ((b->pos[j] - a->pos[j]) * k >> 8);
		p[3] = mix(a->nrm >> 11, b->nrm >> 11, k, 16) << 11 | mix(a->nrm >> 5 & 63, b->nrm >> 5 & 63, k, 32) << 5 | mix(a->nrm & 31, b->nrm & 31, k, 16); memcpy(o->pos, p, 8); o->rgba = a->rgba; o->st[0] = a->st[0]; o->st[1] = a->st[1];
	}
	return first;
}
static void draw(const Row *r, int turn)
{
	static Uniforms u[3][2]; Uniforms *U = UncachedAddr(u[turn]); const Item *it = (const Item *)(r + 1); fm_mat4_t view, persp, vp; int i, j, k, now = -1; Corner *room = bent[turn]; const float *L = r->look, *e = r->eye; const float s = 1 / 131072.f;
	fm_vec4_t sun = { { r->sun[0] * L[0] + r->sun[1] * L[1] + r->sun[2] * L[2], r->sun[0] * L[3] + r->sun[1] * L[4] + r->sun[2] * L[5], r->sun[0] * L[6] + r->sun[1] * L[7] + r->sun[2] * L[8], 0 } };
	mgfx_get_fog(&U[0].fog, &(mgfx_fog_parms_t){ r->fog[0], r->fog[1] }); mgfx_get_lighting(&U[0].light, &(mgfx_lighting_parms_t){ .ambient_color = col(r->cold), .light_count = 1, .lights = &(mgfx_light_parms_t){ .position = { { -sun.x, -sun.y, -sun.z, 0 } }, .color = col(r->warm) } });
	mgfx_get_fog(&U[1].fog, &(mgfx_fog_parms_t){}); mgfx_get_lighting(&U[1].light, &(mgfx_lighting_parms_t){ .ambient_color = WHITE });
	for (i = 0; i < 2; i++) mgfx_get_texturing(&U[i].tex, &(mgfx_texturing_parms_t){ .scale = { i ? ENV : 1, i ? ENV : 1 }, .offset = { 0, 0 } });
	fm_mat4_identity(&view);
	for (i = 0; i < 3; i++) { for (j = 0; j < 3; j++) view.m[j][i] = L[i * 3 + j]; view.m[3][i] = -(L[i * 3] * e[0] + L[i * 3 + 1] * e[1] + L[i * 3 + 2] * e[2]); }
	mg_mat4_perspective(&persp, 2 * atanf(120 / 250.f), 4 / 3.f, 24, 12000); fm_mat4_mul(&vp, &persp, &view);
	mg_set_viewport(&(mg_viewport_t){ 0, 0, WIDE, HIGH, 0, 1, 24, 12000 }); rdpq_set_fog_color(col(r->fogged));
	for (i = 0; i < r->n; i++, it++)
	{
		const Solid *S = (const Solid *)(data + ((const u32 *)data)[it->solid + 1]); const Part *p = (const Part *)(data + S->part); fm_mat4_t m, mv, mvp, n; float z = it->size * s / 32 / 4;
		fm_mat4_identity(&m); for (j = 0; j < 3; j++) for (k = 0; k < 3; k++) m.m[k][j] = it->turn[j * 3 + k] * z;
		for (j = 0; j < 3; j++) m.m[3][j] = it->at[j];
		fm_mat4_mul(&mv, &view, &m); fm_mat4_mul(&mvp, &vp, &m); n = mv; z = 1 / sqrtf(mv.m[0][0] * mv.m[0][0] + mv.m[0][1] * mv.m[0][1] + mv.m[0][2] * mv.m[0][2] + 1e-12f); for (j = 0; j < 3; j++) for (k = 0; k < 3; k++) n.m[j][k] *= z;
		for (j = 0; j < 3; j++) n.m[3][j] = 0;
		z = 60 / sqrtf(mv.m[3][0] * mv.m[3][0] + mv.m[3][1] * mv.m[3][1] + mv.m[3][2] * mv.m[3][2] + 1); for (j = 0; j < 4; j++) for (k = 0; k < 3; k++) mv.m[j][k] *= z;	/* only the mirror reads this, and it squares lengths in 16 bits: near is enough, the direction counts */
		for (j = 0; j < S->parts; j++, p++)
		{
			int unlit = p->kind == LIGHT || p->kind == GLOW || p->kind == WATER || p->kind == LAMP || p->kind == VEIL, w = p->kind == SHINE || p->kind == CHROME, how = p->kind | it->more << 8;
			if (now != how) { now = how; mode(p->kind, it->more); mg_uniform_load(of[w][MGFX_BINDING_FOG], &U[unlit || w].fog); mg_uniform_load(of[w][MGFX_BINDING_LIGHTING], &U[unlit || w].light); if (p->kind != WATER) mg_uniform_load(of[w][MGFX_BINDING_TEXTURING], &U[w].tex); }
			if (p->kind == WATER) mgfx_set_texturing_inline(of[0][MGFX_BINDING_TEXTURING], &(mgfx_texturing_parms_t){ .scale = { 1, 1 }, .offset = { 0, -it->arg * 8 } });
			if (p->kind >= LIGHT) rdpq_set_prim_color(col(it->rgba));
			if (!j || w) mgfx_set_matrices_inline(of[w][MGFX_BINDING_MATRICES], &(mgfx_matrices_parms_t){ mvp.m[0], mv.m[0], n.m[0] });
			if (!j) { if (S->other && it->arg) { mg_bind_vertex_buffer(bend(S, it->arg, room)); room += S->corners; } else mg_bind_vertex_buffer(data + S->corner); }
#ifdef TALK
			if (it->solid + 1 != link_->spent[7])	/* to weigh a solid: gen/weigh.py leaves it out */
#endif
			rspq_block_run(block[it->solid][j]);
		}
	}
}
/* Two dimensions, last: the caption, and the veil between scenes. */
static void over(const Row *r)
{
	if (r->word) { const u16 *w = (const u16 *)(data + pack.words) + (r->word - 1) * 4; surface_t s = surface_make_linear(data + (w[2] << 16 | w[3]), FMT_IA8, w[0], w[1]); rdpq_set_mode_standard(); rdpq_mode_blender(RDPQ_BLENDER_MULTIPLY); rdpq_mode_combiner(RDPQ_COMBINER_TEX); rdpq_tex_blit(&s, (WIDE - w[0]) / 2, 200, 0); }
	if (r->veil & 255) { rdpq_set_mode_standard(); rdpq_mode_combiner(RDPQ_COMBINER_FLAT); rdpq_mode_blender(RDPQ_BLENDER_MULTIPLY); rdpq_set_prim_color(col(r->veil)); rdpq_fill_rectangle(0, 0, WIDE, HIGH); }
}
/* A picture's worth of sound: the notes that begin in each of its two fields, then the echo from side to side. */
static u32 field, note, ring; static s16 *sound;
static int play(u32 pic)
{
	int k, i, n = 0;
	if (pic * 2 != field) { u32 v; for (v = 0; v < VOICES; v++) { mixer_ch_stop(v); mixer_ch_set_vol_ramp(v, 0, 0, 0); }	/* a new voice would begin at full volume */
		memset(echo, 0, ECHO * 4); field = pic * 2; for (note = 0; note < pack.song_n && song[note].when < field; note++) ; }
	for (k = 0; k < 2; k++, field++)
	{
		int m = (((field + 1) * 800 / 3) - (field * 800 / 3)) * 2;
		for (; note < pack.song_n && song[note].when <= field; note++)
		{
			const Note *o = song + note; float l = o->left / 255.f, r = o->right / 255.f;
			if (o->sound != 255) { mixer_ch_play(o->voice, wave + o->sound); mixer_ch_set_freq(o->voice, o->freq); }
			mixer_ch_set_vol_ramp(o->voice, l, r, o->slow * 16);
		}
		mixer_poll(sound + n * 2, m); n += m;
	}
	for (i = 0; i < n; i++)
	{
		s16 *e = echo[ring]; int a = e[0], b = e[1], l = sound[i * 2] + a, r = sound[i * 2 + 1] + b; l = l > 32767 ? 32767 : l < -32768 ? -32768 : l; r = r > 32767 ? 32767 : r < -32768 ? -32768 : r;
		e[0] = (sound[i * 2 + 1] * 56 + b * 96) >> 8; e[1] = (sound[i * 2] * 56 + a * 96) >> 8; if (++ring == ECHO) ring = 0;
		sound[i * 2] = l; sound[i * 2 + 1] = r;
	}
	return n;
}
int main(void)
{
	static const u8 M[16] = { 'A', 'X', 'O', 1, 'L', 'I', 'N', 'K', 2, 'N', 'E', 'O', 'N', 3, '6', '4' }; u32 i, j, pic = 0, start, t; int turn = 0, buffers; surface_t depth; Row *row; const Sound *so;
#ifdef TALK
	debug_init_isviewer();
#endif
	display_init(RESOLUTION_320x240, DEPTH_32_BPP, 3, GAMMA_NONE, FILTERS_RESAMPLE_ANTIALIAS); rdpq_init(); mg_init(); depth = surface_alloc(FMT_RGBA16, WIDE, HIGH); register_VI_handler(on_blank);
	rom = rompak_search_ext(".bin", 0); dma_read(({ data_cache_hit_writeback_invalidate(&pack, sizeof pack); &pack; }), rom, sizeof pack);
	data = bring(pack.solids, pack.solids_n); rows = bring(pack.rows, pack.rows_n * 4 + 4); so = bring(pack.sounds, pack.sounds_n * sizeof(Sound)); song = bring(pack.song, pack.song_n * sizeof(Note)); { u8 *pcm = bring(pack.pcm, pack.pcm_n); wave = calloc(pack.sounds_n, sizeof *wave); for (i = 0; i < pack.sounds_n; i++) wave[i] = (waveform_t){ .name = "", .bits = 16, .channels = 1, .frequency = so[i].rate, .len = so[i].len, .loop_len = so[i].loop, .mem = CachedAddr(pcm + so[i].at) }; }
	pipe = pipeline(0, 0); mirror = pipeline(MGFX_FEATURE_ENV_MAP, 1);
	block = calloc(((u32 *)data)[0], sizeof *block);
	for (i = 0; i < ((u32 *)data)[0]; i++)
	{
		const Solid *S = (const Solid *)(data + ((u32 *)data)[i + 1]); const Part *p = (const Part *)(data + S->part); block[i] = calloc(S->parts, sizeof **block); for (j = 0; j < S->parts; j++) block[i][j] = record(p + j); if (S->other) bent_n += S->corners;
	}
	for (i = 0; i < 3; i++) bent[i] = malloc_uncached_aligned(16, bent_n * 2 * sizeof(Corner) + 16);
	audio_init(RATE, 4); mixer_init(VOICES); for (i = 0; i < VOICES; i++) mixer_ch_set_limits(i, 16, 128000, 0); buffers = audio_get_buffer_length(); (void)buffers; echo = calloc(ECHO, 4); sound = malloc_uncached_aligned(16, 1200 * 4 * 2); field = ~0u;
	row = malloc_uncached_aligned(16, sizeof(Row) + MOST * sizeof(Item) + 16);
	link_ = malloc_uncached(sizeof(Link)); memset(link_, 0, sizeof *link_); link_->self = (u32)link_ & 0x7fffff; for (i = 0; i < 16; i++) link_->magic[i] = M[i];
	start = beat;
	for (;; )
	{
		surface_t *s; u32 n, ask = link_->ask;
		if (ask) { if (ask == link_->ready) continue; pic = ask - 1; } else { t = (beat - start) >> 1; if (link_->shown && t > pic) { link_->late += t - pic; pic = t; } }
		if (pic >= pack.rows_n) { if (ask) pic = pack.rows_n - 1; else { pic = 0; start = beat; link_->shown = 0; } }
		t = TICKS_READ(); dma_read(row, rom + pack.rows + rows[pic], rows[pic + 1] - rows[pic]); link_->spent[0] = TICKS_DISTANCE(t, TICKS_READ());
		while (!(s = display_try_get())) ;
		link_->spent[2] = TICKS_DISTANCE(t, TICKS_READ());
		rdpq_attach(s, &depth); rdpq_clear_z(ZBUF_MAX); draw(row, turn); over(row); link_->spent[1] = TICKS_DISTANCE(t, TICKS_READ());
		rspq_flush(); n = play(pic); link_->many = n; link_->sound = (u32)sound & 0x7fffff; if (!ask) audio_push(sound, n, false);	/* while the RSP is at work on the faces */
		link_->spent[3] = TICKS_DISTANCE(t, TICKS_READ());
		if (ask) { rdpq_detach_wait(); link_->spent[4] = TICKS_DISTANCE(t, TICKS_READ()); link_->where = (u32)s->buffer & 0x7fffff; link_->ready = ask; display_show(s); start = beat - pic * 2; }
		else { rdpq_detach_show(); link_->shown++; while (((beat - start) >> 1) < pic) ; }
		pic++; turn = (turn + 1) % 3;
	}
}
