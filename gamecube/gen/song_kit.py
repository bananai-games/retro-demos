"""The Dreamcast's gen/song.py, which reads the notes, under a name of its own."""
import importlib.util
_ = importlib.util.spec_from_file_location('dreamcast_song', '../dreamcast/gen/song.py'); song = importlib.util.module_from_spec(_); _.loader.exec_module(song)
# two more than the Dreamcast has: an organ, and short plucked notes for the jungle and the chase
song.PARTS.update(organ=(4, 'flute', .15, .1, (2, .95, 20, 12)), pluck=(4, 'harp', .26, -.25, (0, .05, 16, 8)))
