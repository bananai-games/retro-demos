"""python film.py: build/demo.mp4, asking the demo for its pictures one after the other, each with its sound."""
from shoot import *
from film_ import film
class Console(Ares):
    """As the other consoles' cores behave: run() is a sixtieth of a second, image() what is on the screen."""
    rate, fps = 32000, 60
    def __init__(s, rom='build/demo.z64'): super().__init__(rom); s.n, s.snd, s.im = 0, [], None
    def run(s):
        if s.n % 2 == 0: s.im = s.picture(s.n//2); s.snd.append(np.frombuffer(s.ram(s.word(7), s.word(9)*4), '>i2').astype('<i2').tobytes())
        s.n += 1
    def image(s): return s.im
many = lambda: struct.unpack('>I', open('build/assets.bin', 'rb').read(16)[12:])[0]
if __name__ == '__main__': film(Console, 1, many()*2)
