/* The console without anybody's library: its ports, its registers, a little arithmetic. */
#pragma once
typedef unsigned u32; typedef unsigned char u8; typedef unsigned short u16; typedef short s16; typedef int s32; typedef unsigned long long u64;
#define R32(a) (*(volatile u32 *)(a))
#define R16(a) (*(volatile u16 *)(a))
#define R8(a) (*(volatile u8 *)(a))
#define NV(a) R32(0xfd000000+(a))
static inline void out32(u16 p, u32 v) { __asm__ volatile("outl %0,%1" :: "a"(v), "Nd"(p)); }
static inline u32 in32(u16 p) { u32 v; __asm__ volatile("inl %1,%0" : "=a"(v) : "Nd"(p)); return v; }
static inline void out8(u16 p, u8 v) { __asm__ volatile("outb %0,%1" :: "a"(v), "Nd"(p)); }
static inline u8 in8(u16 p) { u8 v; __asm__ volatile("inb %1,%0" : "=a"(v) : "Nd"(p)); return v; }
static inline u64 ticks(void) { u32 a, d; __asm__ volatile("rdtsc" : "=a"(a), "=d"(d)); return (u64)d << 32 | a; }
static inline float sinf_(float a) { __asm__("fsin" : "+t"(a)); return a; }
static inline float cosf_(float a) { __asm__("fcos" : "+t"(a)); return a; }
static inline float sqrtf_(float a) { __asm__("sqrtss %0,%0" : "+x"(a)); return a; }
static inline float absf(float a) { return a < 0 ? -a : a; }
#define MHZ 733
void *memcpy(void *, const void *, __SIZE_TYPE__); void *memset(void *, int, __SIZE_TYPE__);
void disc_ask(u32 sector, u32 many, void *to); int disc_done(void); void disc_read(u32 sector, u32 many, void *to);
void song_start(const u32 *song); void song_more(void); void song_piece(s16 *o, int n);
extern volatile u32 song_go, song_tick, song_want; extern volatile float song_muffle;
