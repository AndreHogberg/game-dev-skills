"""Shared by the picture scripts of this folder: reading pictures, CIE Lab, camera numbers. Needs numpy, scipy, Pillow."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def stop(text):
    sys.exit("ERROR: " + text)


def linear(rgb8):
    """sRGB 0..255 -> linear light 0..1"""
    a = np.asarray(rgb8, np.float32) / 255
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def lab(rgb8):
    """sRGB 0..255 -> CIE Lab (D65). L 0 black .. 100 white, a green/red, b blue/yellow"""
    t = linear(rgb8) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]], np.float32)
    t = t / np.array([.9505, 1, 1.089], np.float32)
    f = np.where(t > .008856, np.cbrt(t), 7.787 * t + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def lightness(y):
    """linear luminance 0..1 -> L 0..100"""
    return np.where(y > .008856, 116 * np.cbrt(y) - 16, 903.3 * y)


def picture(path):
    if not Path(path).is_file():
        stop(f"no such picture: {path}")
    return np.asarray(Image.open(path).convert("RGB"))


def pixels_per_metre(camera, lines):
    """camera = 'ANGLE,DISTANCE,FOV,LINES' as in the neighbouring skills: degrees down, metres to the figure, vertical field of view.
    The LINES of the camera are only its default picture height; what counts is the height of the picture at hand."""
    v = [float(x) for x in camera.split(",")]
    if len(v) < 3:
        stop("--camera wants ANGLE,DISTANCE,FOV[,LINES], for example 53,15,36,1080")
    return lines / (2 * v[1] * math.tan(math.radians(v[2] / 2)))


def place(text):
    """'50,46' in per cent -> (.5, .46)"""
    x, y = (float(v) / 100 for v in text.split(","))
    return x, y
