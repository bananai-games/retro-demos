// The emulator Gearcoleco, without a window, moved from here through its own
// MCP server. It must be in ../../tools/gear.
import {spawn} from 'node:child_process'; import {readFileSync, writeFileSync} from 'node:fs'; import {fileURLToPath} from 'node:url'; import {dirname, join} from 'node:path';
const HERE = dirname(fileURLToPath(import.meta.url)).replaceAll('\\', '/'), GEAR = join(HERE, '../../tools/gear').replaceAll('\\', '/');
export const B = HERE + '/build/';
export class Emu {
	constructor() {
		this.p = spawn(GEAR + '/Gearcoleco.exe', ['--mcp-stdio', '--headless', '--portable'], {cwd: GEAR}); this.id = 0; this.w = {}; this.b = ''; this.p.stderr.on('data', () => {}); this.p.on('exit', (c, s) => { if (!this.over) { console.log('the emulator stopped:', c, s); process.exit(1); } });
		this.p.stdout.on('data', d => { this.b += d; let i; while ((i = this.b.indexOf('\n')) >= 0) { const l = this.b.slice(0, i).trim(); this.b = this.b.slice(i + 1); try { const m = JSON.parse(l); this.w[m.id]?.(m); delete this.w[m.id]; } catch {} } });
	}
	rpc(method, params = {}) { const id = ++this.id; return new Promise((r, j) => { this.w[id] = r; setTimeout(() => j(new Error('timeout ' + method + JSON.stringify(params).slice(0, 80))), 60000).unref(); this.p.stdin.write(JSON.stringify({jsonrpc: '2.0', id, method, params}) + '\n'); }); }
	async call(name, args = {}) { const r = await this.rpc('tools/call', {name, arguments: args}); return r.result ?? r; }
	async start(cart = 'axo-neon.col') {
		await this.rpc('initialize', {protocolVersion: '2024-11-05', capabilities: {}, clientInfo: {name: 'axo', version: '1'}}); this.p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n');
		await this.call('load_bios', {file_path: B + 'bios.rom', type: 'os7'}); await this.call('load_media', {file_path: B + cart}); await this.call('debug_pause');
		this.map = readFileSync(B + cart.replace('.col', '.map'), 'utf8'); this.held = 0;
	}
	where(n) { return parseInt((this.map.match(new RegExp('([0-9A-F]{8})\\s+_' + n + '\\s')) || [])[1], 16); }
	text(r) { return r.content?.map(c => c.text || '').join(' ') ?? JSON.stringify(r); }
	async step(n = 1) { while (n > 0) { const k = Math.min(60, n); await this.call('debug_step_frame', {frames: k, mode: 'sync'}); n -= k; } }
	async photo(file) { const r = await this.call('get_screenshot'); writeFileSync(file, Buffer.from(r.content.find(c => c.type === 'image').data, 'base64')); }
	end() { this.over = true; this.p.kill(); }
}
