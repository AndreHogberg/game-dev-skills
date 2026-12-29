"""unity_masks.py: turns NAME_ORM.png (occlusion, roughness, metal) into NAME_Mask.png for Unity's Lit shaders.

    python unity_masks.py crate/crate_ORM.png "out/*/*_ORM.png"

Red = metal, green = occlusion, blue = 0, alpha = smoothness (1 - roughness). URP: the same picture goes into "Metallic Map" (takes red and alpha) and into
"Occlusion Map" (takes green). HDRP: into "Mask Map". Switch sRGB off for it. Whoever loads the .glb itself with the package glTFast does not need it.
Written after Unity's documentation; the files were made, but nobody has looked at them in Unity yet. Needs numpy and Pillow."""
import glob, sys
import numpy as np
from PIL import Image


def main():
    files = [f for a in sys.argv[1:] for f in sorted(glob.glob(a))]
    if not files: raise SystemExit(__doc__ if len(sys.argv) < 2 or "-h" in sys.argv[1] else f"no file {' '.join(sys.argv[1:])}")
    for f in files:
        if "_ORM" not in f: raise SystemExit(f"{f}: the name has to end with _ORM.png")
        o = np.asarray(Image.open(f).convert("RGB"))
        out = f.replace("_ORM", "_Mask")
        Image.fromarray(np.dstack([o[..., 2], o[..., 0], np.zeros_like(o[..., 0]), 255 - o[..., 1]])).save(out)
        print(f"written: {out}")


if __name__ == "__main__": main()
