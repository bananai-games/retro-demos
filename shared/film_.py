"""A console's own pictures and sound into build/demo.mp4, 60 a second, its points as wide as a
television draws them; Blender, which has an encoder, puts them together. From a demo's film.py:
film(console, first, last)."""
import sys, os, glob
def big(q):
    from PIL import Image
    n, size, b = q; im = Image.frombytes('RGB', size, b); k = 1080/size[1]*(1 if size[1] < 300 else 1); w = round(1080*(size[0]/size[1]*8/7 if size[1] < 230 and size[0] == 256 else 4/3)); im = im.resize((size[0]*5, size[1]*5), 0).resize((w, 1080), Image.LANCZOS); o = Image.new('RGB', (1920, 1080)); o.paste(im, ((1920-w)//2, 0)); o.save(f'build/g/{n:05d}.jpg', quality=93, subsampling=0)
def play(c, first, last):
    import wave; at = 0
    for n in range(1, last+1):
        c.run()
        if n == first-1: at = len(b''.join(c.snd))
        if n >= first: im = c.image(); yield n-first+1, im.size, im.tobytes()
    w = wave.open('build/film.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(round(c.rate*60/c.fps)); w.writeframes(b''.join(c.snd)[at:]); w.close()
def blender(out):
    import bpy
    s = bpy.context.scene; fs = sorted(glob.glob(out+'/g/*.jpg')); s.sequence_editor_create(); q = s.sequence_editor.strips
    st = q.new_image('film', fs[0], 1, 1); [st.elements.append(os.path.basename(f)) for f in fs[1:]]; q.new_sound('song', out+'/film.wav', 2, 1)
    s.frame_start, s.frame_end = 1, len(fs); r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1920, 1080, 100, 60
    s.view_settings.view_transform = 'Standard'; s.sequencer_colorspace_settings.name = 'sRGB'; i = r.image_settings
    try: i.media_type = 'VIDEO'
    except Exception: pass
    i.file_format = 'FFMPEG'; f = r.ffmpeg; f.format, f.codec, f.constant_rate_factor, f.ffmpeg_preset, f.gopsize = 'MPEG4', 'H264', 'HIGH', 'GOOD', 60; f.audio_codec, f.audio_bitrate = 'AAC', 256; f.audio_mixrate = 48000
    r.filepath = out+'/demo.mp4'; r.use_file_extension = False; bpy.ops.render.render(animation=True)
def film(console, first, last):
    import subprocess; from concurrent.futures import ProcessPoolExecutor
    os.makedirs('build/g', exist_ok=True); it = play(console(), first, last)
    for f in glob.glob('build/g/*.jpg'):
        if int(os.path.basename(f)[:5]) > last-first+1: os.remove(f)
    with ProcessPoolExecutor(6) as p:      # a few hundred at a time, or they would all wait in memory
        while True:
            some = [q for _, q in zip(range(480), it)]
            if not some: break
            list(p.map(big, some, chunksize=16))
    subprocess.run(['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe', '-b', '--factory-startup', '-P', os.path.abspath(__file__), '--', os.path.abspath('build').replace('\\', '/')], stdout=open('build/film.log', 'w'), stderr=subprocess.STDOUT, check=True); print(os.path.getsize('build/demo.mp4')//1000, 'KB')
if 'blender' in sys.argv[0].lower() and '--' in sys.argv: blender(sys.argv[-1])
