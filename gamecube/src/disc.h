/* The disc: a list of what is on it, what all scenes share, then for each scene its solids and pictures, and its rows. */
#define BLOCK (128*1024)
#define BLOCKS 14
#define SCENES 6
typedef struct { u32 magic, rows, scenes, shared, shared_bytes, blocks, pad[2]; struct { u32 at, bytes, rows_at, block, row, pad[3]; } scene[SCENES+1]; u32 row_at[]; } List;
extern const List *list; extern u8 *shared, *pack[2]; extern volatile u32 disc_waits;
void disc_start(void); void disc_goes_on(int row); int scene_of(int row); const void *row_of(int n);
