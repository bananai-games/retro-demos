"""The song: 80 bars at 8 frames a sixteenth (112 beats a minute), in A minor
and C major. A bar is a chord and a style; the leads are four bars long."""
N = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def midi(s): return N[s[:-1]]+12*(int(s[-1])+1)
LOW = 45                                       # A2, the lowest the chip has
def period(m): return min(1023, round(3579545/32/(440*2**((m-69)/12))))
CH = {'Am':('A2',['A4','C5','E5','A5']),'F':('F3',['A4','C5','F5','A5']),'C':('C3',['G4','C5','E5','G5']),'G':('G3',['G4','B4','D5','G5']),
      'Em':('E3',['G4','B4','E5','G5']),'Dm':('D3',['A4','D5','F5','A5']),'E':('E3',['G#4','B4','E5','G#5']),'Bb':('A#2',['A#4','D5','F5','A#5'])}
NAMES = list(CH)
# styles: 0 arps alone, 1 arps bass, 2 full, 3 soft and slow, 4 driving, 5 city, 6 last chord
LEADS = {
 'theme': 'E5 . . D5 . . C5 . D5 . E5 . A5 . . .|F5 . . E5 . . D5 . C5 . D5 . C5 . . .|G5 . . E5 . . D5 . E5 . G5 . C6 . . .|B5 . A5 . G5 . D5 . G5 . . . B4 . C5 .',
 'theme2':'E5 . A5 . G5 . E5 . D5 . E5 . C5 . . .|F5 . A5 . C6 . A5 . G5 . F5 . E5 . C5 .|E5 . G5 . C6 . B5 . G5 . E5 . D5 . E5 .|D5 . G5 . B5 . D6 . C6 . B5 . G5 . . .',
 'bounce':'A5 . C5 F5 . A5 . . G5 . F5 . A5 . . .|B5 . D5 G5 . B5 . . A5 . G5 . B5 . . .|G5 . B4 E5 . G5 . . F#5 . E5 . B5 . . .|A5 . . E5 . . C5 . D5 . E5 . A4 . . .',
 'bounce2':'C6 . A5 . F5 . A5 . C6 . . . A5 . . .|D6 . B5 . G5 . B5 . D6 . . . B5 . . .|E6 . D6 . B5 . G5 . B5 . . . E5 . G5 .|A5 . . . C6 . B5 . A5 . . . . . . .',
 'sea':   'A5 . . . . . . . E5 . . . . . . .|G5 . . . . . . . B5 . . . . . . .|A5 . . . . . G5 . F5 . . . . . . .|E5 . . . G5 . . . C5 . . . . . . .',
 'sea2':  'C6 . . . . . B5 . A5 . . . E5 . . .|B5 . . . . . A5 . G5 . . . E5 . . .|A5 . . . C6 . . . A5 . . . F5 . . .|G5 . . . . . E5 . D5 . . . E5 . . .',
 'cube':  'A5 E5 C5 E5 A5 E5 C5 E5 B5 E5 C5 E5 C6 . . .|A5 E5 C5 E5 A5 E5 C5 E5 G5 E5 C5 E5 E5 . . .|A5 F5 C5 F5 A5 F5 C5 F5 C6 F5 C5 F5 A5 . . .|B5 G5 D5 G5 B5 G5 D5 G5 D6 . B5 . G5 . . .',
 'city':  'E5 . . . . . . . A5 . . . B5 . C6 .|A5 . . . . . . . F5 . . . G5 . A5 .|G5 . . . . . . . E5 . . . G5 . C6 .|B5 . . . . . A5 . G5 . . . D5 . . .',
 'end':   'G5 . E5 . C5 . E5 . G5 . . . C6 . . .|B5 . G5 . D5 . G5 . B5 . . . D6 . . .|C6 . . B5 . . A5 . E5 . A5 . C6 . . .|A5 . . G5 . . F5 . A5 . . . G5 . . .',
 'end2':  'E6 . . D6 . . C6 . G5 . C6 . E6 . . .|D6 . . C6 . . B5 . G5 . B5 . D6 . . .|C6 . . B5 . . A5 . E5 . A5 . C6 . . .|C6 . A5 . F5 . A5 . C6 . D6 . E6 . D6 .',
 'last':  'C6 . . . . . . . . . . . . . . .|. . . . . . . . . . . . . . . .|. . . . . . . . . . . . . . . .|. . . . . . . . . . . . . . . .'}
def four(prog, style, lead=None): return [(c, style, lead, i) for i, c in enumerate(prog.split())]
A, B, S, D, E = 'Am F C G', 'F G Em Am', 'Am Em F C', 'Am Am F G', 'C G Am F'
SONG = (four(A, 1)+four(A, 2, 'theme')+four(A, 2, 'theme2')                # 0  the tunnel
      + four(B, 4, 'bounce')+four(B, 4, 'bounce2')+four(B, 4, 'bounce')    # 12 the ball
      + four(S, 3, 'sea')+four(S, 3, 'sea2')+four(S, 3, 'sea')             # 24 the sea bed
      + four(D, 4)+four(D, 4, 'cube')+four(D, 4, 'cube')                   # 36 the solids
      + four(A, 5, 'city')+four(A, 5, 'city')+four(A, 5, 'theme2')         # 48 the city
      + four(E, 2, 'end')+four(E, 4, 'end2')+four(E, 2, 'end')+four(E, 4, 'end2')+[('C', 6, 'last', i) for i in range(4)])  # 60 the end
def write(f):
    notes = sorted({midi(n) for l in LEADS.values() for n in l.replace('|', ' ').split() if n != '.'} |
                   {midi(n) for b, a in CH.values() for n in a+[b]} | {midi(b)+12 for b, a in CH.values()})
    ix = {m: i+1 for i, m in enumerate(notes)}; assert min(notes) >= LOW
    f.write('/* Made by gen/song.py. */\nconst unsigned int notes[] = {0,'+','.join(str(period(m)) for m in notes)+'};\n')
    f.write('const unsigned char chords[] = {'+','.join(str(ix[midi(n)]) for b, a in CH.values() for n in [b]+a)+'};\n')
    f.write('const unsigned char octave[] = {'+','.join(str(ix[midi(b)+12]) for b, a in CH.values())+'};\n')
    names = list(LEADS); d = []
    for l in LEADS.values():
        bars = [b.split() for b in l.split('|')]; assert [len(b) for b in bars] == [16]*4, l
        d += [ix[midi(n)] if n != '.' else 0 for b in bars for n in b]
    f.write('const unsigned char leads[] = {'+','.join(map(str, d))+'};\n')
    f.write('const unsigned char song[] = {'+','.join(f'{NAMES.index(c)<<4|s},{(names.index(l)*4+i) if l else 255}' for c, s, l, i in SONG)+'};\n')
    f.write(f'#define BARS {len(SONG)}\n')
if __name__ == '__main__': write(open('src/song.h', 'w', newline='\n')); print(len(SONG), 'bars', round(len(SONG)*128/59.92, 1), 's')
