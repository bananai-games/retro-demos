"""The console's own pictures and sound into build/demo.mp4: 60 pictures a second,
points as wide as a television draws them (32:35). python film.py; Blender, which
has an encoder, puts them together."""
import sys, os, glob
OUT = os.path.abspath('build').replace('\\', '/'); LAST = 8984
def big(q):
    from PIL import Image
    n, size, b = q; im = Image.frombytes('RGB', size, b).resize((1280, 1120), 0).resize((1410, 1080), Image.LANCZOS); o = Image.new('RGB', (1920, 1080)); o.paste(im, (255, 0)); o.save(f'build/g/{n:05d}.jpg', quality=93, subsampling=0)
def play():
    import wave; from shoot import Console
    c = Console('build/demo.bin')
    for n in range(1, LAST+1): c.run(); im = c.image(); yield n, im.size, im.tobytes()
    w = wave.open('build/film.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b''.join(c.snd)); w.close()
def blender():
    import bpy
    s = bpy.context.scene; fs = sorted(glob.glob(OUT+'/g/*.jpg'))[:LAST]; s.sequence_editor_create(); q = s.sequence_editor.strips
    st = q.new_image('film', fs[0], 1, 1); [st.elements.append(os.path.basename(f)) for f in fs[1:]]; q.new_sound('song', OUT+'/film.wav', 2, 1)
    s.frame_start, s.frame_end = 1, len(fs); r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1920, 1080, 100, 60
    s.view_settings.view_transform = 'Standard'; s.sequencer_colorspace_settings.name = 'sRGB'; i = r.image_settings
    try: i.media_type = 'VIDEO'
    except Exception: pass
    i.file_format = 'FFMPEG'; f = r.ffmpeg; f.format, f.codec, f.constant_rate_factor, f.ffmpeg_preset, f.gopsize = 'MPEG4', 'H264', 'HIGH', 'GOOD', 60; f.audio_codec, f.audio_bitrate = 'AAC', 256; f.audio_mixrate = 48000
    r.filepath = OUT+'/demo.mp4'; r.use_file_extension = False; bpy.ops.render.render(animation=True)
if __name__ == '__main__':
    if 'blender' in sys.argv[0].lower(): blender()
    else:
        import subprocess; from concurrent.futures import ProcessPoolExecutor
        os.makedirs('build/g', exist_ok=True); it = play()
        with ProcessPoolExecutor(6) as p:      # a few hundred at a time, or they would all wait in memory
            while True:
                some = [q for _, q in zip(range(480), it)]
                if not some: break
                list(p.map(big, some, chunksize=16))
        subprocess.run(['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe', '-b', '--factory-startup', '-P', 'film.py'], stdout=open('build/film.log', 'w'), stderr=subprocess.STDOUT, check=True); print(os.path.getsize('build/demo.mp4')//1000, 'KB')
