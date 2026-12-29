"""What all pieces of one set share: camera, style, substances, the shapes that return. The description files beside it import from here
(track_barrier.py, track_barrier_end.py), so one change here changes the whole set. This is no description itself.

The set: roadside things of a cheerful kart race, shiny toy plastic, no dirt, seen by a low camera behind the kart."""
from recipes import RECIPES as STOCK

CAMERA = dict(eye=1.5, distance=5., fov=60., height=1080.)
CLEAN = True  # smooth and pale is meant, the checker need not mention it


def plastic(colour, rough=(.10, .36)): return {**STOCK["gloss"], "colour": colour, "rough": rough}


RECIPES = dict(red=plastic("#dc2b26"), cream=plastic("#f3e9d4"), yellow=plastic("#ffbe1a"), navy=plastic("#39435e", (.26, .46)))
