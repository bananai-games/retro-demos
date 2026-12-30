/* The first thing the console runs from our disc: it asks for the demo's pieces one after the other, and says where the demo begins.
   The console reads for us; what it calls and in which order is how every GameCube disc starts. */
typedef unsigned int u32;
#define DOL 0x10000
static u32 head[64] __attribute__((aligned(32)));
#define H ((volatile u32 *)((u32)head | 0x40000000))          /* read past the cache: the disc wrote it */
static int step;
static void begin(void (*say)(const char *, ...)) { step = 0; }
static int next(void **to, int *many, int *from) {
    if (!step++) { *to = head; *many = 256; *from = DOL; return 1; }
    for (; step < 20; step++) { int i = step-2; if (H[36+i]) { *to = (void *)H[18+i]; *many = (H[36+i]+31) & ~31; *from = DOL+H[i]; return 1; } }
    return 0;
}
static void *end(void) { return (void *)H[56]; }
__attribute__((section(".first"))) void first(void **b, void **n, void **e) { *b = begin; *n = next; *e = end; }
