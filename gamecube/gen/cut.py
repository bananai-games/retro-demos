"""Run by Blender: from the emulator's pictures and sound to build/demo.mp4, from the demo's first picture to its last. The held
picture before it is bright and the first one is nearly black: there it begins; the song begins with its first note after
a silence, not with what the console plays before the film is started."""
import bpy, sys, os, aud, numpy as np
out = os.path.abspath('build').replace('\\', '/'); N = int(sys.argv[-1]); a = aud.Sound.file(out+'/film.wav'); d = a.data(); rate = int(a.specs[0]); loud = np.abs(d).max(1); w = loud[:len(loud)//320*320].reshape(-1, 320).max(1); quiet = [k for k in range(30, 900) if w[k-30:k].max() < .003 and w[k] > .003]; begin = quiet[-1]*320; e = d[begin:begin+int(N/59.94*rate)]
s = bpy.context.scene; s.sequence_editor_create(); q = s.sequence_editor.strips; r = s.render; r.fps, r.fps_base = 60, 1.001; s.view_settings.view_transform = 'Standard'; s.sequencer_colorspace_settings.name = 'sRGB'; i = r.image_settings
m = q.new_movie('film', out+'/film.avi', 1, 1, fit_method='ORIGINAL'); w, h = m.elements[0].orig_width, m.elements[0].orig_height; many = m.frame_duration
r.resolution_x, r.resolution_y, r.resolution_percentage = 32, 24, 100; m.transform.scale_x = m.transform.scale_y = 32/w; i.file_format = 'PNG'; r.filepath = out+'/probe.png'; L = []
for n in range(1, many-N+30):
    s.frame_set(n); bpy.ops.render.render(write_still=True); p = bpy.data.images.load(r.filepath, check_existing=False); v = np.array(p.pixels[:]).reshape(-1, 4)[:, :3].mean(); bpy.data.images.remove(p); L.append(v)
    if len(L) > 3 and L[-2] > .2 and v < .12: break
first = len(L); print('CUT picture', w, h, m.elements[0].orig_fps, many, 'begins at', first, 'after', np.round(L[-3:], 3), '; sound', rate, 'begins at', round(begin/rate*59.94, 1), 'of', len(d)/rate, '; peak', round(float(np.abs(e).max()), 3), '; at the limit', int((np.abs(e) > .999).sum()), '; loudness by bar', [round(float(np.sqrt((x**2).mean())), 3) for x in np.array_split(e, N//112)])
r.resolution_x, r.resolution_y = 1920, 1080; m.frame_start = 2-first; m.transform.scale_x, m.transform.scale_y = 1440/w, 1080/h; m.transform.filter = 'CUBIC_MITCHELL'; t = q.new_sound('song', out+'/film.wav', 2, 1); t.frame_start = 2-begin/rate*59.94; s.frame_start, s.frame_end = 1, N
if 'still' in sys.argv:
    i.file_format = 'JPEG'; r.resolution_percentage = 33
    for n in range(20, N, N//16): s.frame_set(n); r.filepath = out+f'/still-{n:05d}.jpg'; bpy.ops.render.render(write_still=True)
    sys.exit()
try: i.media_type = 'VIDEO'
except Exception: pass
i.file_format = 'FFMPEG'; f = r.ffmpeg; f.format, f.codec, f.constant_rate_factor, f.ffmpeg_preset, f.gopsize = 'MPEG4', 'H264', 'HIGH', 'GOOD', 60; f.audio_codec, f.audio_bitrate = 'AAC', 256; f.audio_mixrate = 48000; r.filepath = out+'/demo.mp4'; r.use_file_extension = False; bpy.ops.render.render(animation=True)
