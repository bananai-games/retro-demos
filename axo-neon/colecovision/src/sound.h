/* The tunes and what plays them are in bank 3; these are called from anywhere. */
enum { N_NONE, N_JUMP, N_BLOW, N_POP, N_TRAP, N_FRUIT, N_CATCH, N_ANGRY, N_BOLT, N_HIT, N_LIFE, N_HURT };
void play(u8 tune); void quiet(void); void noise(u8 n); void sound(void); void hold(u8 on);
void play_(u8 tune); void quiet_(void); void sound_(void); void hold_(u8 on);
extern u8 fx, fx_age, fx_rank;
