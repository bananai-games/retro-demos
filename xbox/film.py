"""python film.py: build/demo.mp4. The demo is asked for one picture at a time, and each is read together with exactly the piece of
the song that sounds under it, so that nothing can be lost or late. "small": a lighter copy too. "run": the demo is left alone instead, in real
time, and says how many pictures have come late, and where."""
import sys; from xbox import *
MAKE = """
import bpy, sys, os
into, rate, n, kb = sys.argv[-4:]; into = os.path.abspath(into); s = bpy.context.scene; s.sequence_editor_create(); q = s.sequence_editor; make = q.strips
V = [make.new_movie(f'v{i}', os.path.abspath(f'build/film{i}.avi'), 1, 1+2000*i) for i in range(-(-int(n)//2000))]; make.new_sound('a', os.path.abspath('build/film.wav'), 2, 1); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 640*int(rate), 480*int(rate), 100
for v in V if int(rate) > 1 else (): v.transform.scale_x = v.transform.scale_y = int(rate); v.transform.filter = 'NEAREST' if hasattr(v.transform, 'filter') else None
s.render.fps, s.render.fps_base, s.frame_start, s.frame_end = 60, 1.001, 1, int(n); s.view_settings.view_transform = 'Standard'; s.sequencer_colorspace_settings.name = 'sRGB'; s.render.use_sequencer = True; i = s.render.image_settings
if hasattr(i, 'media_type'): i.media_type = 'VIDEO'
i.file_format = 'FFMPEG'; f = s.render.ffmpeg; f.format, f.codec, f.audio_codec, f.audio_bitrate, f.constant_rate_factor, f.video_bitrate = 'MPEG4', 'H264', 'AAC', 256, 'NONE', int(kb); f.maxrate = int(kb)*2; f.gopsize = 30; s.render.filepath = into; s.render.use_file_extension = False; bpy.ops.render.render(animation=True)
"""
def avi(path, many):
    """Pictures without any squeezing, one after the other: the simplest film there is; no longer than 4 GB, so it is made in pieces of 2000."""
    n = 640*480*3; f = open(path, 'wb'); ch = lambda k, b: k+struct.pack('<I', len(b))+b; hd = struct.pack('<14I', 16683, n*60, 0, 16, many, 0, 1, n, 640, 480, 0, 0, 0, 0); st = b'vidsDIB '+struct.pack('<I2H8I4H', 0, 0, 0, 0, 1001, 60000, 0, many, n, 0xffffffff, 0, 0, 0, 640, 480); bm = struct.pack('<3I2H6I', 40, 640, 480, 1, 24, 0, n, 0, 0, 0, 0)
    head = b'LIST'+struct.pack('<I', 4+8+len(hd)+8+4+8+len(st)+8+len(bm))+b'hdrl'+ch(b'avih', hd)+b'LIST'+struct.pack('<I', 4+8+len(st)+8+len(bm))+b'strl'+ch(b'strh', st)+ch(b'strf', bm); movi = 4+many*(8+n); f.write(b'RIFF'+struct.pack('<I', (4+len(head)+8+movi+8+16*many) & 0xffffffff)+b'AVI '+head+b'LIST'+struct.pack('<I', movi & 0xffffffff)+b'movi'); return f
if __name__ == '__main__':
    import numpy as np, wave
    if 'run' in sys.argv:
        d = Xbox(); N = d.talk()['pictures']; d.poke('late', 0); a = d.talk()['now']; t0 = time.time(); t = last = d.talk(); bad = []
        while t['now'] < N-130: time.sleep(2); t = d.talk(); bad += [(round(last['now']/112), t['late']-last['late'])]*(t['late']-last['late'] > 3); last = t
        print('by itself:', t['now']-a, 'pictures in', round(time.time()-t0, 2), 's; late', t['late'], '; heaviest', t['heavy'], 'us; where, by bar:', bad); sys.exit()
    d = Xbox(step=1); N = d.talk()['pictures']; w = wave.open('build/film.wav', 'wb'); w.setparams((2, 2, 48000, 0, 'NONE', '')); t0 = time.time()
    for n in range(1, N+1):
        i = (n-1) % 2000
        if not i: many = min(2000, N+1-n); f = avi(f'build/film{n//2000}.avi', many)
        q, a = d.picture(n); w.writeframes(a); f.write(b'00db'+struct.pack('<I', 640*480*3)+np.frombuffer(q, 'u1').reshape(480, 640, 4)[::-1, :, :3].tobytes())
        if i == many-1: f.write(b'idx1'+struct.pack('<I', 16*many)+b''.join(b'00db'+struct.pack('<3I', 16, 4+k*(8+640*480*3), 640*480*3) for k in range(many))); f.close()
    w.close(); d.close(); print(N, 'pictures in', round(time.time()-t0, 1), 's'); open('build/make.py', 'w').write(MAKE)
    W_ = [('build/demo.mp4', 2, 24000)]+[('build/small.mp4', 1, 1150)]*('small' in sys.argv); B = [subprocess.Popen(['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe', '-b', '--factory-startup', '-P', 'build/make.py', '--', into, str(rate), str(N), str(kb)], stdout=open(into+'.log', 'w'), stderr=subprocess.STDOUT) for into, rate, kb in W_]
    for b, (into, *_) in zip(B, W_): b.wait(); print(into, os.path.getsize(into) >> 10, 'KB')
