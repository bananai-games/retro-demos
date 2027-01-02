// node checks.mjs <what>: the things a game alone does not show. over: nobody at
// the pad, until GAME OVER, and on again; pause; attract; sound; bare: no module.
import {Emu, B} from './emu.mjs'; import {execFileSync} from 'node:child_process'; import {writeFileSync} from 'node:fs';
const what = process.argv[2], e = new Emu(); await e.start(what === 'bare' ? 'bare.col' : undefined); const P = [];
const rd = async (n, k = 1) => parseInt(JSON.parse(e.text(await e.call('read_memory', {area: 2, offset: e.where(n).toString(16).padStart(4, '0'), size: k}))).data.trim().split(/\s+/).reverse().join(''), 16);
const wr = async (n, v) => e.call('write_memory', {area: 2, offset: e.where(n).toString(16).padStart(4, '0'), bytes: v});
const run = async k => { for (; k > 0; k -= 600) await e.call('controller_macro', {commands: [{wait: Math.min(k, 600)}]}); }, tap = async b => e.call('controller_macro', {commands: [{press: b}, {wait: 4}, {release: b}, {wait: 4}]});
const look = async s => { const f = B + `c${process.pid}-${P.length}.png`; await e.photo(f); P.push(f); console.log(what, s, 'phase', await rd('phase'), 'lives', await rd('lives'), 'ticks', await rd('ticks', 2), 'cave', await rd('cave_now') + 1, 'lost', await rd('late')); };
await run(30); if (what === 'maker') { await run(40); await look('maker'); } await run(200);
// what the hundred look like: from the cave before, as if it were cleared
const short = async () => { await tap('left_button'); await run(45); await tap('down'); await tap('down'); await tap('left_button'); await run(45); };
const jump = async n => { await wr('cave_now', (n - 2).toString(16).padStart(2, '0')); await wr('phase_left', '01 00'); await wr('phase', '02'); await run(+(process.env.LATER || 150)); };
if (what === 'maker') { await look('title'); await tap('left_button'); await run(30); await look('menu'); await tap('down'); await tap('left_button'); await run(30); await tap('up'); await look('password'); await tap('left_button'); await run(10); await look('wrong'); await tap('right_button'); await run(30); await tap('left_button'); await run(40); await look('100'); }
if (what === 'word') { await tap('left_button'); await run(45); await tap('down'); await tap('left_button'); await run(45); const w = process.argv[3], A = 'BCDFGHJKLMNPRSTV'; for (let i = 0; i < 4; i++) { for (let k = A.indexOf(w[i]); k > 0; k--) await tap('up'); await tap('right'); } await look('typed'); await tap('left_button'); await run(60); await look('there'); }
if (what === 'tour') { await tap('left_button'); await run(45); await tap('left_button'); await run(150); for (const n of process.argv.slice(3).map(Number)) { await jump(n); await look(n); } }
const die = async () => { await wr('lives', '01'); await e.call('write_memory', {area: 2, offset: (e.where('player') + 12).toString(16), bytes: '02'}); await run(90); };
if (what === 'over') { await short(); await run(200); await die(); await look('over'); await tap('left_button'); await run(60); await look('goes on'); await run(140); await die(); await tap('right_button'); await run(40); await look('ends'); }
if (what === 'pause') { await short(); await run(200); await tap('asterisk'); await look('a'); await run(60); await look('b'); await tap('asterisk'); await run(60); await look('c'); }
if (what === 'bare') await look('message');                  // build/bare.col: the module's switch is never on
if (what === 'attract') { await look('title'); await run(1000); await look('begins'); await run(400); await look('plays'); await run(400); await look('ends'); await run(100); await look('then'); await tap('left_button'); await run(60); await look('pressed'); }
e.end();
if (P.length) execFileSync('python', ['-I', '-c', `import sys
from PIL import Image
I=[Image.open(p).convert('RGB') for p in sys.argv[2:]];w,h=I[0].size;c=min(7*('tour' in sys.argv[1])+3,len(I));o=Image.new('RGB',(w*c,h*-(-len(I)//c)))
for i,m in enumerate(I):o.paste(m,(i%c*w,i//c*h))
o.save(sys.argv[1])`, B + (process.env.SHEET || what) + '.png', ...P]);
