"""Example for propkit.py: the post alone, it closes the last barrier of a row. See track_barrier.py."""
from toy_family import CAMERA, CLEAN, RECIPES
from track_barrier import post

NAME = "track_barrier_end"
SIZE = 512
BELOW = .002
FOOTPRINT = (.49, .49)


def build(p): post(p)
