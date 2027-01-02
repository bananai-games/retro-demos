"""The film: build/play.avi, recorded by film.mjs out of a build made with FILM=,
with a strip beside it that says in large letters what is going on.
python film.py            build/film.mp4, 1920 by 1080
python film.py sheet      only a few pictures of it, in build/strip.png"""
import sys, os, re, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); os.chdir(HERE)
FF = os.environ.get('FFMPEG', 'ffmpeg'); IN = 'build/play.avi'; W, H, SIDE = 1920, 1080, 480
def font(size, weight): f = ImageFont.truetype('../../dreamcast/assets/outfit-variable.ttf', size); f.set_variation_by_axes([weight]); return f
def run(*a): return subprocess.run([FF, '-hide_banner', *a], capture_output=True, text=True, encoding='utf-8', errors='replace')
# ---- when each cave begins: the picture goes black for a moment before it
log = run('-i', IN, '-vf', 'blackdetect=d=0.05:pic_th=0.995:pix_th=0.05', '-an', '-f', 'null', '-').stderr
black = [(float(a), float(b)) for a, b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', log)]; length = re.search(r'Duration: (\d+):(\d+):([\d.]+)', log); length = int(length[1])*3600+int(length[2])*60+float(length[3])
start = black[0][1] if black[0][0] < .2 else 0; later = [b for b in black if b[0] > .2][1:];       # the first is between who made it and the title
starts = [int(x) for x in open('../build/film.bin.txt').read().split()]
print('black:', black, 'length', length); assert len(later) >= 5, later
def at(tick): c = max(k for k in range(5) if starts[k] <= tick); return later[c][1]+(tick-starts[c])/59.92
# ---- what the strip says, from which tick on: a heading and a few words
SAY = [
    (None, 'AXO NEON', 'A new game\nfor a console\nof 1982'),
    (1, 'STICK', 'Walk left\nand right'),
    (130, 'LEFT BUTTON', 'Jump, up\nthrough\nthe ledges'),
    (235, 'RIGHT BUTTON', 'Blow bubbles\nand catch\nthe enemies'),
    (330, 'BURST IT', 'The enemy\nturns into\nfruit:\ntake it!'),
    (627, 'URCHINS\nAND CRABS', 'Crabs run\nat you when\nthey see you'),
    (980, 'TOGETHER', 'Burst many\nat once:\n500, 1000,\n2000, 4000...'),
    (1460, 'HOLD JUMP', 'Ride on\nthe bubbles\nto get higher'),
    (1900, 'LIGHTNING', 'Burst this one\nand it shoots\nboth ways'),
    (2274, 'HURRY', 'A caught enemy\ngets out again,\nand it is angry'),
    (3201, 'THE GIANT', 'Bubbles do\nnothing to it'),
    (3440, 'LIGHTNING', 'This hurts it:\neight hits\nto win'),
    (4100, 'MIND', 'the small\nurchins\nit spits'),
    (5315, 'BEATEN!', 'It rains fruit'),
    ('end', 'FREE ROM', '100 caves and\nthis short game.\nThe link is below.\nIt needs the\nSuper Game\nModule'),
]
def strip(n, head, words):
    im = Image.new('RGB', (SIDE, H), (14, 10, 34)); d = ImageDraw.Draw(im)
    for y in range(H): d.line((0, y, SIDE, y), fill=(14+y*26//H, 10+y*6//H, 34+y*44//H))
    d.rectangle((0, 0, 5, H), fill=(255, 104, 190)); x = 38
    d.text((x, 44), 'AXO NEON', font=font(54, 800), fill=(255, 214, 92)); d.text((x, 112), 'playable on ColecoVision', font=font(32, 500), fill=(150, 220, 255))
    size = 64
    while max(d.textlength(l, font=font(size, 800)) for l in head.split('\n')) > SIDE-x-24: size -= 2
    y = 330
    for l in head.split('\n'): d.text((x, y), l, font=font(size, 800), fill=(255, 130, 205)); y += size+10
    y += 22; size = 56
    while max(d.textlength(l, font=font(size, 600)) for l in words.split('\n')) > SIDE-x-24: size -= 2
    for l in words.split('\n'): d.text((x, y), l, font=font(size, 600), fill=(255, 255, 255)); y += size+14
    d.text((x, 960), 'The whole game, free:', font=font(32, 500), fill=(150, 220, 255)); d.text((x, 1000), 'bananai.games', font=font(46, 800), fill=(255, 214, 92))
    f = f'build/strip{n}.png'; im.save(f); return f
won = later[5][1] if len(later) > 5 else length-7
times = [0 if t is None else won if t == 'end' else at(t) for t, *_ in SAY]; print('the strip changes at', [round(t, 1) for t in times]); files = [strip(n, h, w) for n, (_, h, w) in enumerate(SAY)]
with open('build/strip.txt', 'w') as f:
    for n, p in enumerate(files): f.write(f"file '{HERE}/{p}'\nduration {(times+[length])[n+1]-times[n]:.3f}\n")
    f.write(f"file '{HERE}/{files[-1]}'\n")
GRAPH = f'[0:v]scale=2560:1920:flags=neighbor,scale=1344:1008:flags=area,pad={W-SIDE}:{H}:48:36,setsar=1,fps=60[g];[1:v]fps=60,setsar=1[s];[g][s]hstack=shortest=1[o];[o]format=yuv420p[v]'
base = ['-y', '-i', IN, '-f', 'concat', '-safe', '0', '-i', 'build/strip.txt', '-filter_complex', GRAPH, '-map', '[v]']
if sys.argv[1:] == ['sheet']:
    P = []
    for n, t in enumerate(times):
        run('-ss', f'{min(t+1.5, length-.5):.2f}', '-i', IN, '-frames:v', '1', '-y', 'build/one.png'); im = Image.open('build/one.png').convert('RGB').resize((W-SIDE, H), 0); o = Image.new('RGB', (W, H)); o.paste(im, (0, 0)); o.paste(Image.open(files[n]), (W-SIDE, 0)); P.append(o.resize((480, 270)))
    s = Image.new('RGB', (1920, 270*-(-len(P)//4))); [s.paste(p, (k % 4*480, k//4*270)) for k, p in enumerate(P)]; s.save('build/strip.png')
else:
    r = run(*base, '-map', '0:a', '-ss', f'{start:.3f}', '-af', 'loudnorm=I=-15:TP=-1.5,aresample=48000', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', 'build/film.mp4')
    print(r.stderr[-300:] if r.returncode else f"{os.path.getsize('build/film.mp4')//1000} KB")
