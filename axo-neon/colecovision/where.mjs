// node where.mjs <frames of blowing> <frames traced>: where the time goes, by
// function, counting instructions. The names are the linker's.
import {Emu, B} from './emu.mjs'; import {readdirSync, readFileSync, mkdirSync, rmSync} from 'node:fs';
const [n, k] = process.argv.slice(2).map(Number), dir = B + 'trace/'; mkdirSync(dir, {recursive: true}); for (const f of readdirSync(dir)) rmSync(dir + f);
const e = new Emu(); await e.start(); await e.step(40); await e.call('controller_macro', {commands: [{press: 'left_button'}, {wait: 4}, {release: 'left_button'}, {wait: 240}, {press: 'right_button'}, {wait: 20}, {press: 'right'}, {wait: 60}, {release: 'right'}, {press: 'left'}, {wait: 60}, {release: 'left'}]});
await e.step(260 + n); await e.photo(B + 'sheet.png');
console.log(e.text(await e.call('set_trace_log', {enabled: true, output: 'disk', output_path: dir, disk_size: '100MB', filters: ['cpu.instructions']})).slice(0, 300)); await e.step(k); await e.call('set_trace_log', {enabled: false}); e.end();
const syms = {}; // bank -> [address, name], out of the listings the linker has filled in
for (const f of ['main', 'video', 'show', 'sound', 'game', 'caves']) { const bk = f === 'sound' ? 3 : f === 'show' || f === 'caves' ? 6 : 7; for (const l of readFileSync(B + f + '.rst', 'latin1').split('\n')) { const m = l.match(/^\s+([0-9A-F]{6,8})\s.*\s(_\w+)::?\s*$/); if (m) (syms[bk] ??= []).push([parseInt(m[1], 16) & 0xFFFF, m[2]]); } }
for (const m of e.map.matchAll(/^\s+(0000[89AB][0-9A-F]{3})\s+(__\w+)/gm)) syms[7].push([parseInt(m[1], 16), m[2]]);
for (const k in syms) syms[k].sort((a, b) => a[0] - b[0]);
// T-states, near enough: by what the instruction touches.
function cost(op, bytes) {
	const n = bytes.split(' ').length; if (/^(LDIR|LDDR)/.test(op)) return 21; if (/^(OUTI|LDI|OTIR|CPI)/.test(op)) return 16;
	if (/\(I[XY]/.test(op)) return /^(INC|DEC)/.test(op) ? 23 : 19; if (/^CALL/.test(op)) return 17; if (/^(RET)/.test(op)) return 10; if (/^PUSH/.test(op)) return /I[XY]/.test(op) ? 15 : 11; if (/^POP/.test(op)) return /I[XY]/.test(op) ? 14 : 10;
	if (/^JP/.test(op)) return 10; if (/^(JR|DJNZ)/.test(op)) return 11; if (/^(IN|OUT)/.test(op)) return 11; if (/^(ADD|SBC|ADC) (HL|I[XY])/.test(op)) return n > 1 ? 15 : 11;
	let t = n * 4 + (/\(/.test(op) ? 3 : 0); if (/\(\$?[0-9A-F]{4}|\(\w*_\w+/.test(op)) t = /A,|,A/.test(op) ? 13 : n > 3 ? 20 : 16; else if (/^LD \w\w,\$/.test(op)) t = 10; else if (n == 2 && !/^(SRL|SLA|RL|RR|SRA|BIT|SET|RES)/.test(op)) t = 7; return t;
}
const T = []; let now = null, seen = '';
for (const f of readdirSync(dir)) for (const l of readFileSync(dir + f, 'latin1').split('\n')) {
	const m = l.match(/\] (...):([0-9A-F]{4}) .* IM:\d \S+ (.+?)\s\s+([0-9A-F ]+?)\s*$/); if (!m) continue; const a = parseInt(m[2], 16), bk = a < 0xC000 ? 7 : parseInt(m[1], 16); let best = '?', t = cost(m[3], m[4]);
	for (const [q, name] of syms[bk] || []) { if (q > a) break; best = name; }
	if (best === '_wait_frame' && seen !== best) { now = {all: 0}; T.push(now); } seen = best;
	if (now && best !== '_wait_frame') { now[best] = (now[best] || 0) + t; now.all += t; }
}
T.pop(); console.log('each picture, in T of 59736:', T.map(t => t.all).join(' ')); T.sort((a, b) => b.all - a.all);
const names = [...new Set(T.flatMap(t => Object.keys(t)))].map(n => [n, T.reduce((v, t) => v + (t[n] || 0), 0) / T.length]).sort((a, b) => b[1] - a[1]).slice(0, +process.argv[4] || 22);
for (const [n, v] of names) console.log(v.toFixed(0).padStart(6), String(T[0][n] || 0).padStart(6), n); console.log('  mean  worst');
