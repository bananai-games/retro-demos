"""build/f/ and the song into build/scene.mp4, 60 pictures a second, points as wide
as a television draws them (8:7). python film.py makes the pictures and the sound,
then Blender, which has an encoder, puts them together."""
import sys, os, glob
OUT = os.path.abspath('build').replace('\\', '/'); LAG = 1
if 'bpy' not in sys.modules and not any('blender' in a.lower() for a in sys.argv[:1]):
    import subprocess; from concurrent.futures import ProcessPoolExecutor
    from PIL import Image
    sys.path.insert(0, 'gen'); import song
def big(f):
    from PIL import Image
    im = Image.open(f).convert('RGB').resize((1280, 1200), 0).resize((1316, 1080), Image.LANCZOS); o = Image.new('RGB', (1920, 1080)); o.paste(im, (302, 0)); o.save(f.replace('/f/', '/g/').replace('.png', '.jpg'), quality=97, subsampling=0)
def blender():
    import bpy
    s = bpy.context.scene; fs = sorted(glob.glob(OUT+'/g/*.jpg')); s.sequence_editor_create(); q = s.sequence_editor.strips
    st = q.new_image('film', fs[0], 1, 1); [st.elements.append(os.path.basename(f)) for f in fs[1:]]; q.new_sound('song', OUT+'/film.wav', 2, 1+LAG)
    s.frame_start, s.frame_end = 1, len(fs); r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1920, 1080, 100, 60
    s.view_settings.view_transform = 'Standard'; s.sequencer_colorspace_settings.name = 'sRGB'; i = r.image_settings
    try: i.media_type = 'VIDEO'
    except Exception: pass
    i.file_format = 'FFMPEG'; f = r.ffmpeg; f.format, f.codec, f.constant_rate_factor, f.ffmpeg_preset, f.gopsize = 'MPEG4', 'H264', 'HIGH', 'GOOD', 60; f.audio_codec, f.audio_bitrate = 'AAC', 256; f.audio_mixrate = 48000
    r.filepath = OUT+'/scene.mp4'; r.use_file_extension = False; bpy.ops.render.render(animation=True)
if __name__ == '__main__':
    if 'blender' in sys.argv[0].lower(): blender()
    else:
        os.makedirs('build/g', exist_ok=True); [os.remove(f) for f in glob.glob('build/g/*')]
        with ProcessPoolExecutor(6) as p: list(p.map(big, [f.replace('\\', '/') for f in sorted(glob.glob('build/f/*.png'))[3:]], chunksize=32))
        song.wav(song.frames(), 'build/film.wav', fps=60)
        subprocess.run(['C:/Program Files/Blender Foundation/Blender 5.3/blender.exe', '-b', '--factory-startup', '-P', 'film.py'], stdout=open('build/film.log', 'w'), stderr=subprocess.STDOUT, check=True); print(os.path.getsize('build/scene.mp4')//1000, 'KB')
