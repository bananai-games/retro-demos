/* Between main.c and show.c. */
enum { PINK = 13, WHITE = 15, CYAN = 7, RED = 8, GOLD = 10, LILAC = 5, SUN = 11 };
typedef struct { u8 on, x, y, kind; } Drawn;
extern Drawn drawn[BUBBLES];
extern u8 bubble_colour, frame, shown_lives, giant_step, giant_x, giant_y, giant_seen, giant_pose, digits[7];
extern u32 shown_score; extern u8 look_now[96], keys; extern char word[5]; extern u8 word_told;
u8 letter(char c); void print(u8 row, u8 col, const char *s, u8 colour); void middle(u8 row, const char *s, u8 colour);
const u8 *skin(u8 r, u8 c); void tint(u8 row, const char *s, u8 colour); void paint(u8 r, u8 c); void draw_cave(void); void number(u32 v); void called(char *s); void maker(void); u8 calm_rows(void); void head(void); void tell_word(void); void word_of(u8 k); u8 menu(void); void status(void); void draw_figures(void); void draw_quick(void); void ears(void);
u8 title(void); void won(void); u8 wait_press(u16 most); void picture(u8 b); void screen(u8 on);
