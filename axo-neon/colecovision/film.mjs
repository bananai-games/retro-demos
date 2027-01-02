// node film.mjs <ticks> [photos at these frames...]: a build made with FILM=
// plays by itself; this watches it. FILM=name: into build/name.avi too.
import {Emu, B} from './emu.mjs'; import {execFileSync} from 'node:child_process';
const at = process.argv.slice(3).map(Number), most = +process.argv[2], e = new Emu(); await e.start(process.env.CART); const P = [];
const A = Object.fromEntries(['late', 'phase', 'score', 'cave_now', 'lives'].map(n => [n, e.where(n).toString(16).padStart(4, '0')]));
const rd = async (n, k) => parseInt(JSON.parse(e.text(await e.call('read_memory', {area: 2, offset: A[n], size: k}))).data.trim().split(/\s+/).reverse().join(''), 16);
if (process.env.FILM) console.log(e.text(await e.call('start_video_recording', {file_path: B + process.env.FILM + '.avi', quality: 'high', aspect_ratio: '4:3'})));
const run = async k => { for (; k > 0; k -= 600) { const r = await e.call('controller_macro', {commands: [{wait: Math.min(k, 600)}]}); if (r.isError) console.log(e.text(r)); } };
await run(+(process.env.TITLE || 60)); await e.call('controller_macro', {commands: [{press: 'left_button'}, {wait: 4}, {release: 'left_button'}]});
let t = 0; for (const a of [...at, most]) { await run(a - t); t = a; const f = B + `f${process.pid}-${P.length}.png`; await e.photo(f); P.push(f); console.log('at', a, 'cave', await rd('cave_now', 1) + 1, 'phase', await rd('phase', 1), 'score', await rd('score', 2) * 10, 'lives', await rd('lives', 1), 'lost', await rd('late', 1)); }
if (process.env.FILM) console.log(e.text(await e.call('stop_video_recording')));
e.end();
execFileSync('python', ['-I', '-c', `import sys
from PIL import Image
I=[Image.open(p).convert('RGB') for p in sys.argv[2:]];w,h=I[0].size;c=min(4,len(I));o=Image.new('RGB',(w*c,h*-(-len(I)//c)))
for i,m in enumerate(I):o.paste(m,(i%c*w,i//c*h))
o.save(sys.argv[1])`, B + (process.env.SHEET || 'sheet') + '.png', ...P]);
