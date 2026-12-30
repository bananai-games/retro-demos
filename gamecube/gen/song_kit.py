"""The Dreamcast's gen/song.py, which reads the notes, under a name of its own."""
import importlib.util
_ = importlib.util.spec_from_file_location('dreamcast_song', '../dreamcast/gen/song.py'); song = importlib.util.module_from_spec(_); _.loader.exec_module(song)
