"""python film.py: build/demo.mp4, the demo left to run by itself, with its sound, from its first picture."""
from shoot import *
from film_ import film
many = lambda: int(next(open('build/pictures.txt')))
if __name__ == '__main__': film(Demo, 1, many()+6); leave()
