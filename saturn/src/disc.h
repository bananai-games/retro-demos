/* The disc, read by our own hand: asked for a stretch of sectors, it fills a buffer by itself at 300 KB a second, and
feed(), once a picture, takes from there what has come. */
#define CD(o) W(0x25890000 + (o))
enum { CMOK = 1, DRDY = 2, EHST = 0x80, ESEL = 0x40, EFLS = 0x200 };
static u32 disc_to, disc_left;		/* where the next sector goes; how many are to come */
static void order(u16 a, u16 b, u16 c, u16 d)
{
	CD(8) = ~CMOK; CD(0x18) = a; CD(0x1c) = b; CD(0x20) = c; CD(0x24) = d;
	while (!(CD(8) & CMOK)) ;
}
static void flag(u16 f) { while (!(CD(8) & f)) ; }
static void disc_open(void)
{
	CD(8) = ~(EFLS | ESEL); order(0x0400, 0, 0, 0x040f);		/* begin, at double speed */
	do order(0, 0, 0, 0); while ((CD(0x18) >> 8 & 15) > 4 || !(CD(0x18) >> 8 & 15));	/* until the disc turns */
	CD(8) = ~EFLS; order(0xe000, 0, 0, 0); flag(EFLS);		/* it looks at the disc once */
	CD(8) = ~ESEL; order(0x48fc, 0, 0, 0); flag(ESEL);
	CD(8) = ~ESEL; order(0x6000, 0, 0, 0); flag(ESEL);		/* 2048 bytes a sector */
	CD(8) = ~ESEL; order(0x3000, 0, 0, 0); flag(ESEL);
}
static void ask_for(u32 sector, u32 many, u32 to)
{
	sector += 150; disc_to = to; disc_left = many;
	order(0x1080 | sector >> 16, sector, 0x0080 | many >> 16, many);
}
static void feed(void)
{
	u32 n, i; volatile u32 *o;
	if (!disc_left) return;
	order(0x5100, 0, 0, 0); n = CD(0x24); if (n > 8) n = 8;
	if (n > disc_left) n = disc_left;
	if (!n) return;
	CD(8) = ~(DRDY | EHST); order(0x6300, 0, 0, n); flag(DRDY);
	for (o = (volatile u32 *)disc_to, i = n * 64; i; i--, o += 8)
	{
		o[0] = L(0x25818000); o[1] = L(0x25818000); o[2] = L(0x25818000); o[3] = L(0x25818000); o[4] = L(0x25818000); o[5] = L(0x25818000); o[6] = L(0x25818000); o[7] = L(0x25818000);
	}
	order(0x0600, 0, 0, 0); disc_to += n * 2048; disc_left -= n;
}
static void read_all(void) { while (disc_left) feed(); }
