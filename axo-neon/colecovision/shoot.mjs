// node shoot.mjs "90 press:left_button 10 release:left_button 120 ...": frames to wait,
// buttons; each number ends with a photo. Together in build/sheet.png.
import {Emu, B} from './emu.mjs'; import {execFileSync} from 'node:child_process';
const e = new Emu(); await e.start(); const P = []; let f = 0;
for (const w of process.argv.slice(2).join(' ').split(/\s+/)) {
	if (w.includes(':')) { const [a, b] = w.split(':'); await e.call('controller_button', {player: 1, button: b, action: a}); continue; }
	await e.step(+w); f += +w; P.push(B + `s${P.length}.png`); await e.photo(P.at(-1));
}
const rd = async (n, k = 1) => { const a = e.where(n); const m = JSON.parse(e.text(await e.call('read_memory', {area: 2, offset: a.toString(16).padStart(4, '0'), size: k}))); return m.data ?? JSON.stringify(m); };
for (const n of ['late', 'ticks', 'phase', 'cave_now', 'score', 'lives']) console.log(n, await rd(n, 2)); console.log(e.text(await e.call('get_z80_status')).slice(0, 200)); e.end();
execFileSync('python', ['-I', '-c', `import sys
from PIL import Image
I=[Image.open(p).convert('RGB') for p in sys.argv[2:]];w,h=I[0].size;c=min(3,len(I));o=Image.new('RGB',(w*c,h*-(-len(I)//c)))
for i,m in enumerate(I):o.paste(m,(i%c*w,i//c*h))
o.save(sys.argv[1])`, B + 'sheet.png', ...P]);
