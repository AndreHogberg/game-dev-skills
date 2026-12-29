"""blend.py: starts Blender in the background for the other scripts and writes PNG files without Pillow.

Blender is looked for in this order: --blender PATH, the environment variable BLENDER, the PATH, the usual folders (newest
version first). BLENDER may also be a whole command, for example "python my_queue.py", if several jobs share one machine:
everything after it is handed on to Blender unchanged. BLENDER_THREADS limits the cores. Seen working with Blender 5.3."""
import glob, os, re, shlex, shutil, struct, subprocess, sys, zlib
import numpy as np


def command(blender=None):
    b = blender or os.environ.get("BLENDER") or shutil.which("blender")
    if not b:
        found = [p for d in ("C:/Program Files/Blender Foundation/*/blender.exe", "/Applications/Blender*.app/Contents/MacOS/Blender",
                "/opt/blender*/blender", "/snap/bin/blender") for p in glob.glob(d)]
        b = max(found, key=lambda p: [int(x) for x in re.findall(r"\d+", p)] or [0], default=None)
    if not b:
        raise SystemExit("Blender was not found: set the environment variable BLENDER to its program file, or pass --blender PATH")
    return [b] if os.path.exists(b) else shlex.split(b)


def run(script, args, blender=None, quiet=True):
    """runs a script inside Blender and waits. Shown at once: its lines that begin with ':', and whatever a command in BLENDER says before Blender itself
    starts ("waiting for a free place ..."). The last 60 lines of all are shown when it fails"""
    threads = os.environ.get("BLENDER_THREADS")
    c = command(blender) + ["--background", "--factory-startup"] + (["-t", threads] if threads else []) + ["--python-exit-code", "3", "--python",
            os.path.abspath(script), "--", *map(str, args)]
    try: r = subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", bufsize=1)
    except OSError as e: raise SystemExit(f"Blender could not be started ({e}): {c[0]}")
    last, started = [], False
    for l in r.stdout:
        l = l.rstrip()
        started = started or l.startswith(("Blender ", ":"))
        last = last[-59:] + [l]
        if l.strip(": ") and (not quiet or not started or l.startswith(":")): print(l[1:].strip() if l.startswith(":") else l, flush=True)
    if r.wait():
        print("\n".join(last), flush=True)
        raise SystemExit(f"{os.path.basename(script)} failed inside Blender (code {r.returncode}), see above")


def inside(): return "bpy" in sys.modules or os.path.basename(sys.executable).lower().startswith("blender")


def arguments():
    if inside() and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)  # so that run() can pass each line on at once
        print(":")  # tells run() that Blender itself is speaking now
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [] if inside() else sys.argv[1:]


def signed(argv=None):
    """lets values begin with a minus: argparse takes the -12 in "--camera -12,5,60,1080" for an option, unless it is written as --camera=-12,5,60,1080"""
    out = []
    for x in sys.argv[1:] if argv is None else map(str, argv):
        if re.match(r"-[.\d]", x) and out and re.fullmatch(r"--[a-z-]+", out[-1]): out[-1] += "=" + x
        else: out.append(x)
    return out


def write_png(path, a):
    """a = (h, w), (h, w, 3) or (h, w, 4); uint8 or uint16, first row on top"""
    a = np.asarray(a)
    a = a[..., None] if a.ndim == 2 else a
    h, w, n = a.shape
    if a.dtype not in (np.uint8, np.uint16): raise ValueError("write_png wants uint8 or uint16")
    raw = np.ascontiguousarray(a.astype(">u2") if a.dtype == np.uint16 else a).view(np.uint8).reshape(h, -1)
    raw = np.c_[np.zeros((h, 1), np.uint8), raw].tobytes()
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 16 if a.dtype == np.uint16 else 8, {1: 0, 3: 2, 4: 6}[n], 0, 0,
                0)) + chunk(b"IDAT", zlib.compress(raw, 5)) + chunk(b"IEND", b""))


def png_ok(data):
    """are all check sums of a PNG right and is it complete? A damaged file often still opens"""
    if data[:8] != b"\x89PNG\r\n\x1a\n": return False
    o = 8
    while o + 12 <= len(data):
        n, = struct.unpack(">I", data[o:o + 4])
        t = data[o + 4:o + 8]
        if o + 12 + n > len(data) or zlib.crc32(data[o + 4:o + 8 + n]) != struct.unpack(">I", data[o + 8 + n:o + 12 + n])[0]:
            return False
        if t == b"IEND": return True
        o += 12 + n
    return False
