"""python gen/assets.py: build/assets.bin (with a number: that scene alone, to look at it sooner), what the cartridge holds beside the program: solids, rows, words, sounds, song."""
import sys, os; sys.path.insert(0, 'gen')
import scenes, song; from kit import *; from stage import Scene, BAR
from PIL import ImageDraw, ImageFont, ImageFilter
def word(text, h=28, size=21):
    """In white with a dark edge; the font is Outfit (SIL OFL)."""
    k = 4; f = ImageFont.truetype('assets/outfit-variable.ttf', size*k); f.set_variation_by_axes([800]); w = int(ImageDraw.Draw(Image.new('L', (8, 8))).textlength(text, font=f)/k+12) & ~7; im = Image.new('L', (w*k, h*k)); ImageDraw.Draw(im).text((w*k/2, h*k/2), text, 255, f, anchor='mm')
    a = np.asarray(im.resize((w, h), Image.BOX))/255.; e = np.asarray(im.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3)).resize((w, h), Image.BOX))/255.; return w, h, (np.round((a*.86+.14)*15).astype(int) << 4 | np.round(e*15).astype(int)).astype('u1').tobytes()
def build(only=None):
    M = scenes.ALL if only is None else [scenes.ALL[only-1]]; D = Data(); S = scenes.solids(M); names, at = {}, []; D.put(bytes(4*(len(S)+1)))
    for i, (n, m) in enumerate(S.items()):
        r = np.linalg.norm(np.array(m.v), axis=1).max(); names[n] = (i, r, m.f[0][3][0]); at.append(solid(D, m, S.get(n+'~')))
    D.b[:4*(len(S)+1)] = struct.pack(f'>{len(S)+1}I', len(S), *at)
    s = Scene(names, scenes.WORDS); [m.play(s) for m in M]; rows = s.packed(); faces = {i: len(m.f) for i, m in enumerate(S.values())}
    W = [word(w) for w in s.words]; o = [D.put(b, 16) for _, _, b in W]; words = D.put(b''.join(struct.pack('>2HI', w, h, q) for (w, h, _), q in zip(W, o)))
    snd, pcm, notes, _ = song.build(); out = bytearray(48); H = []
    def put(b, n=None): out.extend(bytes(-len(out) % 16)); H.extend((len(out), len(b) if n is None else n)); out.extend(b)
    put(bytes(D.b)); table = len(rows)*4+4; at = np.cumsum([(table+15) & ~15]+[len(r) for r in rows]); put(b''.join([at.astype('>u4').tobytes().ljust((table+15) & ~15, b'\0')]+rows), len(rows)); H.extend((words, len(W))); put(snd, len(snd)//16); put(notes, len(notes)//12); put(pcm); out[:48] = struct.pack('>12I', *H); open('build/assets.bin', 'wb').write(out)
    n = [sum(faces[struct.unpack('>H', r[k:k+2])[0]] for k in range(88, len(r), 40)) for r in rows]; print(len(S), 'solids,', len(D.b)//1024, 'KB;', len(rows), 'rows,', sum(map(len, rows))//1024, 'KB, items at most', max((len(r)-88)//40 for r in rows), ', faces', int(np.mean(n)), 'at most', max(n), '; sounds', len(pcm)//1024, 'KB,', len(notes)//12, 'changes; in all', len(out)//1024, 'KB')
if __name__ == '__main__': os.makedirs('build', exist_ok=True); build(*map(int, sys.argv[1:]))
