// node play.mjs <held.bin> [photos at these ticks...]: plays what core/play.c
// wrote, on the pad of the emulator, cave after cave, and says how many pictures
// were late. It takes as long as the game does. FILM=name: also build/name.avi.
import {Emu, B} from './emu.mjs'; import {readFileSync} from 'node:fs'; import {execFileSync} from 'node:child_process';
const keys = readFileSync(process.argv[2]), starts = readFileSync(process.argv[2] + '.txt', 'utf8').trim().split(' ').map(Number), at = process.argv.slice(3).map(Number), e = new Emu(); await e.start(); const to = Math.min(+(process.env.TO || 1e9), keys.length);
const A = Object.fromEntries(['late', 'ticks', 'seed', 'phase', 'score', 'cave_now'].map(n => [n, e.where(n).toString(16).padStart(4, '0')]));
const rd = async (n, k) => parseInt(JSON.parse(e.text(await e.call('read_memory', {area: 2, offset: A[n], size: k}))).data.trim().split(/\s+/).reverse().join(''), 16);
const B4 = [[1, 'left'], [2, 'right'], [4, 'left_button'], [8, 'right_button']]; const P = [], photo = async () => { P.push(B + `s${process.pid}-${P.length}.png`); await e.photo(P.at(-1)); };
const press = async (n, k) => { await e.call('controller_macro', {commands: [{press: n}, {wait: k}, {release: n}, {wait: 2}]}); };
await e.step(40); if (process.env.FILM) console.log(e.text(await e.call('start_video_recording', {file_path: B + process.env.FILM + '.avi', quality: 'high', aspect_ratio: '4:3'})));
await e.step(+(process.env.TITLE || 20)); await press('left_button', 4);
const s = 0x5A31 + +(process.env.SEED || 1); let t = 0, n = 0;
for (let c = 0; c < starts.length && starts[c] < to; c++) {
	while ((t = await rd('ticks', 2)) < starts[c] + 3 || t > 60000) { await e.step(3); if (++n > 4000) throw 'lost'; }
	if (!c) await e.call('write_memory', {area: 2, offset: A.seed, bytes: (s & 255).toString(16).padStart(2, '0') + ' ' + (s >> 8).toString(16).padStart(2, '0')});
	const end = Math.min(to, starts[c + 1] ?? keys.length) - 2, l0 = await rd('late', 1), t0 = t; let C = [], held = 0, w = 0;
	const wait = () => { if (w) C.push({wait: w}); w = 0; }, go = async () => { wait(); if (C.length) { const r = await e.call('controller_macro', {commands: C}); if (r.isError) console.log(e.text(r).slice(0, 300)); } C = []; };
	for (let k = t; k < end; k++) {
		if (at.length && k >= at[0]) { await go(); at.shift(); await photo(); }
		const v = keys[k] ^ held; if (v) { wait(); for (const [b, n] of B4) if (v & b) C.push(keys[k] & b ? {press: n} : {release: n}); held = keys[k]; }
		if (++w, C.length > 60) await go();
	}
	wait(); for (const [b, n] of B4) if (held & b) C.push({release: n}); await go();
	const u = await rd('ticks', 2); console.log('cave', c + 1, 'ticks', t0, 'to', u, 'of', end, 'late', (await rd('late', 1) - l0) & 255, 'score', await rd('score', 2) * 10, 'phase', await rd('phase', 1));
}
if (process.env.FILM) { await e.step(+(process.env.TAIL || 420)); console.log(e.text(await e.call('stop_video_recording'))); } else { await e.step(20); console.log('at the end: phase', await rd('phase', 1), 'score', await rd('score', 2) * 10); }
e.end();
if (P.length) execFileSync('python', ['-I', '-c', `import sys
from PIL import Image
I=[Image.open(p).convert('RGB') for p in sys.argv[2:]];w,h=I[0].size;c=min(3,len(I));o=Image.new('RGB',(w*c,h*-(-len(I)//c)))
for i,m in enumerate(I):o.paste(m,(i%c*w,i//c*h))
o.save(sys.argv[1])`, B + (process.env.SHEET || 'sheet') + '.png', ...P]);
