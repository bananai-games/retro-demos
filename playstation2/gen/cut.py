"""Run by Blender for film.py: from the emulator's recording to build/demo.mp4, from the demo's first picture to its last."""
import bpy, sys, os, aud, numpy as np
out = os.path.abspath('build').replace('\\', '/'); N = int(sys.argv[-1]); a = aud.Sound.file(out+'/film.mkv'); d = a.data(); rate = int(a.specs[0]); ch = d.shape[1]
loud = np.abs(d).max(1); w = loud[:rate*4].reshape(-1, 480).max(1); begin = 480*next(i for i in range(20, 400) if w[i] > 4*w[i-6:i].max()); first = max(0, round(begin/rate*60000/1001)-2); e = d[begin:begin+int(N/59.94*rate)]          # the tail of what sounded before, then the first note
print('CUT sound', rate, ch, 'begins at picture', first, '; peak', round(float(np.abs(e).max()), 3), '; at the limit', int((np.abs(e) > .999).sum()), '; loudness by bar', [round(float(np.sqrt((q**2).mean())), 3) for q in np.array_split(e, N//112)])
s = bpy.context.scene; s.sequence_editor_create(); q = s.sequence_editor.strips; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps, r.fps_base = 1920, 1080, 100, 60, 1.001
m = q.new_movie('film', out+'/film.mkv', 1, 1-first, fit_method='ORIGINAL'); w, h = m.elements[0].orig_width, m.elements[0].orig_height; print('CUT picture', w, h, m.elements[0].orig_fps, m.frame_duration); m.transform.scale_x, m.transform.scale_y = 1440/640, 1080/h; m.transform.filter = 'BILINEAR' if h > 600 else 'CUBIC_MITCHELL'
q.new_sound('song', out+'/film.mkv', 2, 1-first); s.frame_start, s.frame_end = 1, N
s.view_settings.view_transform = 'Standard'; s.sequencer_colorspace_settings.name = 'sRGB'; i = r.image_settings
if 'still' in sys.argv:
    i.file_format = 'JPEG'; r.resolution_percentage = 25
    for n in range(4, N, N//16): s.frame_set(n); r.filepath = out+f'/still-{n:05d}.jpg'; bpy.ops.render.render(write_still=True)
    sys.exit()
try: i.media_type = 'VIDEO'
except Exception: pass
i.file_format = 'FFMPEG'; f = r.ffmpeg; f.format, f.codec, f.constant_rate_factor, f.ffmpeg_preset, f.gopsize = 'MPEG4', 'H264', 'HIGH', 'GOOD', 60; f.audio_codec, f.audio_bitrate = 'AAC', 256; f.audio_mixrate = 48000
r.filepath = out+'/demo.mp4'; r.use_file_extension = False; bpy.ops.render.render(animation=True)
