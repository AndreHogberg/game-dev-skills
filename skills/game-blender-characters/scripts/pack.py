"""pack.py LOW.glb OUT.glb --color BC.png [--normal N.png] [--orm ORM.png] [--emissive E.png] [--size 2048]     game mesh + maps -> one finished .glb with one material

    python pack.py low.glb final/newt.glb --color tex/newt_BC.png --normal bake/newt_N.png --orm tex/newt_ORM.png

Part names and joints (empties) stay as they are, so a rig script finds them. The normal map inside a .glb has green UP (glTF, Blender, Godot, Unity).
Unreal's own import of loose .png files wants green DOWN: give it the maps beside the .glb, baked with green down, or tick "Flip Green Channel".
--size makes the maps inside smaller (the loose .png files stay the full ones). Needs numpy, opencv-python."""
import argparse
import os
import sys
import tempfile

import cv2

sys.dont_write_bytecode = True
from common import read_glb, stop, write_glb


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("low"); a.add_argument("out"); a.add_argument("--color", required=True); a.add_argument("--normal"); a.add_argument("--orm"); a.add_argument("--emissive"); a.add_argument("--size", type=int)
    o = a.parse_args()
    parts, points, _ = read_glb(o.low)
    if any(p.uv is None for p in parts):
        stop("these parts have no UVs: " + ", ".join(p.name for p in parts if p.uv is None))
    images = {k: getattr(o, k) for k in ("color", "normal", "orm", "emissive") if getattr(o, k)}
    with tempfile.TemporaryDirectory() as tmp:
        for k, f in images.items():
            q = cv2.imread(f, cv2.IMREAD_COLOR)
            if q is None:
                stop(f"cannot read {f}")
            if o.size and max(q.shape[:2]) > o.size:
                images[k] = os.path.join(tmp, os.path.basename(f))
                cv2.imwrite(images[k], cv2.resize(q, (o.size, o.size), interpolation=cv2.INTER_AREA))
        write_glb(o.out, parts, points, images)
    print(f"{o.out}: {sum(len(p.f) for p in parts)} triangles, {len(parts)} parts, {len(points)} points, {', '.join(images)}, {os.path.getsize(o.out) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
