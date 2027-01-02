"""Everything a person wants of one console's game in a single file: python bundle.py colecovision
makes colecovision/axo-neon-colecovision.zip. The same files always give the same zip."""
import sys, os, zipfile
WHAT = {'colecovision': (('axo-neon.col', 'axo-neon.col'), ('axo-neon.txt', 'axo-neon.txt'),
    ('printed/sheet.pdf', 'to print/labels (A4).pdf'), ('printed/booklet.pdf', 'to print/booklet (A4, both sides).pdf'), ('printed/box.pdf', 'to print/box (A3).pdf'),
    ('printed/booklet-pages.pdf', 'to read/booklet.pdf'),
    ('printed/mock.png', 'pictures/box, booklet and cartridges.png'), ('printed/cover.png', 'pictures/cover.png'), ('printed/box-front.png', 'pictures/box front.png'), ('printed/front.png', 'pictures/label, American.png'), ('printed/front-europe.png', 'pictures/label, European.png'),
    ('printed/assets/shot1.png', 'pictures/the game 1.png'), ('printed/assets/shot2.png', 'pictures/the game 2.png'), ('printed/assets/shot3.png', 'pictures/the game 3.png')),
 'nes': (('axo-neon.nes', 'axo-neon.nes'), ('axo-neon.txt', 'axo-neon.txt'),
    ('printed/sheet.pdf', 'to print/label (A4).pdf'), ('printed/booklet.pdf', 'to print/booklet (A4, both sides).pdf'), ('printed/box.pdf', 'to print/box (A3).pdf'), ('printed/booklet-pages.pdf', 'to read/booklet.pdf'),
    ('printed/mock.png', 'pictures/box, booklet and cartridge.png'), ('printed/box-front.png', 'pictures/box front.png'), ('printed/front.png', 'pictures/label.png'), *((f'printed/assets/shot{k}.png', f'pictures/the game {k}.png') for k in (1, 2, 3, 4, 5)))}
where = sys.argv[1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), where)); name = f'axo-neon-{where}'
with zipfile.ZipFile(name+'.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for a, b in WHAT[where]:
        i = zipfile.ZipInfo(f'{name}/{b}', (2027, 1, 3, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; z.writestr(i, open(a, 'rb').read())
print(name+'.zip', os.path.getsize(name+'.zip')//1024, 'KB')
