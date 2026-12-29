"""Windows only. Presses the outermost pixels of every button of a running game, and the pixels just beside it, with real mouse messages.

  python edge_click.py --title "My Game" --rects buttons.txt --log game.log --hit "pressed: (.+)"
  python edge_click.py --selftest          opens a small window of its own with one good and one wrong button

Finds what a picture cannot show: a button whose clickable area is smaller than its painting, is shifted at one screen size, or has an invisible neighbour on top.
Needs from the game: 1. the rectangles as it really draws them, one per line: name x0 y0 x1 y1 (pixels inside the window; x1, y1 are the first pixels outside),
2. a line in its log at the moment the button goes DOWN (not only when it is clicked), with the name in it; --hit is a regular expression whose first group is that name.
The button is let go far away (--away), so nothing is triggered. The real pointer does not move and the window may lie behind others.
Works only when the program reads window messages (Unreal's Slate, most tools and web views do). A program that polls the device (raw input, DirectInput) ignores them: then every press fails.
Needs nothing but Python. Exit code 1 when a pixel is wrong, 2 when window or rectangles are missing."""
import argparse, ctypes, math, re, sys, tempfile, threading, time
from pathlib import Path

DOWN, UP, MOVE, CLOSE = 0x201, 0x202, 0x200, 0x10


def api():
    if sys.platform != "win32":
        sys.exit("edge_click: works on Windows only")
    u = ctypes.windll.user32
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)          # without it Windows hands out scaled sizes on a scaled desktop
    except OSError:
        pass
    p, i = ctypes.c_void_p, ctypes.c_int
    u.PostMessageW.argtypes = [p, ctypes.c_uint, p, p]; u.DefWindowProcW.argtypes = [p, ctypes.c_uint, p, p]; u.DefWindowProcW.restype = ctypes.c_ssize_t
    u.GetWindowTextW.argtypes = [p, ctypes.c_wchar_p, i]; u.IsWindowVisible.argtypes = [p]
    u.GetClientRect.argtypes = [p, p]; u.GetWindowThreadProcessId.argtypes = [p, p]
    u.CreateWindowExW.restype = p; u.CreateWindowExW.argtypes = [ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint, i, i, i, i, p, p, p, p]
    return u


def find(u, title, pid):
    """the largest visible window of that title or process: (area, handle, width, height)"""
    hits = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def each(h, _):
        name = ctypes.create_unicode_buffer(256); u.GetWindowTextW(h, name, 256); q = ctypes.c_ulong(); u.GetWindowThreadProcessId(h, ctypes.byref(q))
        if u.IsWindowVisible(h) and (q.value == pid if pid else title.lower() in name.value.lower()):
            r = (ctypes.c_long * 4)(); u.GetClientRect(h, r); hits.append((r[2] * r[3], h, r[2], r[3]))
        return True
    u.EnumWindows(each, None)
    return max(hits, default=None)


def read_rects(path):
    out = {}
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        m = re.match(r"(.+?)[\s,;]+(-?[\d.]+)[\s,;]+(-?[\d.]+)[\s,;]+(-?[\d.]+)[\s,;]+(-?[\d.]+)\s*$", line)
        if not m:
            sys.exit(f"edge_click: {path} line {n} is not 'name x0 y0 x1 y1': {line}")
        out[m[1].strip(' "\'')] = [float(m[k]) for k in (2, 3, 4, 5)]
    return out


def check(u, h, rects, log, hit, away, wait):
    """number of wrong pixels"""
    def post(msg, x, y, keys=0):
        u.PostMessageW(h, msg, keys, (int(y) & 0xffff) << 16 | (int(x) & 0xffff))

    def press(x, y):
        at = log.stat().st_size if log.exists() else 0
        post(MOVE, x, y); post(DOWN, x, y, 1); time.sleep(wait); post(MOVE, *away, 1); post(UP, *away); time.sleep(wait)
        with open(log, "rb") as f:
            f.seek(at); return [m[1].strip() for m in re.finditer(hit, f.read().decode("utf-8", "replace"))]
    bad = 0
    for name, (x0, y0, x1, y1) in rects.items():
        # a pixel belongs to the button when its left upper corner lies inside
        l, t, r, b = math.ceil(x0), math.ceil(y0), math.ceil(x1) - 1, math.ceil(y1) - 1; mx, my = (l + r) // 2, (t + b) // 2
        inside = dict(middle=(mx, my), left=(l, my), right=(r, my), top=(mx, t), bottom=(mx, b), left_top=(l, t), right_top=(r, t), left_bottom=(l, b), right_bottom=(r, b))
        beside = dict(left=(l - 1, my), right=(r + 1, my), above=(mx, t - 1), below=(mx, b + 1))
        dead = [k for k, q in inside.items() if press(*q) != [name]]; live = [k for k, q in beside.items() if name in press(*q)]; bad += len(dead) + len(live)
        print(f"{'ok ' if not dead and not live else 'BAD'} {name}: {len(inside) - len(dead)} of {len(inside)} pixels inside react, {len(beside) - len(live)} of {len(beside)} beside it do nothing"
              + (f"; dead inside: {', '.join(dead)}" if dead else "") + (f"; reacts outside: {', '.join(live)}" if live else ""), flush=True)
        if len(dead) == len(inside):
            print("    nothing at all arrived: wrong --hit, wrong log, the window shows another screen, or the program does not read window messages")
    return bad


def selftest(u):
    """a window with two buttons; the second reacts three pixels less on the right than it says"""
    log = Path(tempfile.mkdtemp()) / "selftest.log"; log.write_text(""); real = {"Good": (20, 20, 140, 60), "Short": (20, 80, 137, 120)}; ready = threading.Event(); box = {}
    proc_t = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p)

    @proc_t
    def proc(h, msg, wp, lp):
        if msg == DOWN:
            x, y = (lp or 0) & 0xffff, (lp or 0) >> 16 & 0xffff
            for k, (x0, y0, x1, y1) in real.items():
                if x0 <= x < x1 and y0 <= y < y1:
                    with open(log, "a") as f: f.write(f"button pressed: {k}\n")
        return u.DefWindowProcW(h, msg, wp, lp)

    class Class(ctypes.Structure):
        _fields_ = [("style", ctypes.c_uint), ("proc", proc_t), ("a", ctypes.c_int), ("b", ctypes.c_int), ("inst", ctypes.c_void_p), ("icon", ctypes.c_void_p), ("cursor", ctypes.c_void_p), ("back", ctypes.c_void_p), ("menu", ctypes.c_wchar_p), ("name", ctypes.c_wchar_p)]

    def run():
        c = Class(proc=proc, name="edge_click_test"); u.RegisterClassW(ctypes.byref(c))
        box["h"] = u.CreateWindowExW(0x08000080, "edge_click_test", "edge_click selftest", 0x90000000, 40, 40, 320, 200, None, None, None, None); ready.set()     # no focus, no entry in the task bar
        m = (ctypes.c_byte * 64)()
        while not box.get("end") and u.GetMessageW(m, None, 0, 0) > 0:
            u.TranslateMessage(m); u.DispatchMessageW(m)
    threading.Thread(target=run, daemon=True).start(); ready.wait(5)
    if not box.get("h"):
        sys.exit("edge_click: the test window could not be opened")
    bad = check(u, box["h"], {"Good": (20, 20, 140, 60), "Short": (20, 80, 140, 120)}, log, r"button pressed: (.+)", (300, 180), .03); box["end"] = True; u.PostMessageW(box["h"], MOVE, 0, 0)
    print("selftest", "passed: only the three pixels at the right end of 'Short' were reported" if bad == 3 else f"FAILED: {bad} wrong pixels instead of 3"); return 0 if bad == 3 else 1


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0]); a.add_argument("--title", help="part of the window title"); a.add_argument("--pid", type=int); a.add_argument("--rects"); a.add_argument("--log", type=Path)
    a.add_argument("--hit", default=r"pressed: (.+)"); a.add_argument("--away", default="2,2", help="where the button is let go, x,y: a place without any button"); a.add_argument("--wait", type=float, default=.15, help="seconds after each message; three frames at least"); a.add_argument("--selftest", action="store_true"); a = a.parse_args(); u = api()
    if a.selftest:
        sys.exit(selftest(u))
    if not (a.title or a.pid) or not a.rects or not a.log:
        sys.exit("edge_click: needs --title or --pid, --rects and --log (or --selftest)")
    w = find(u, a.title or "", a.pid)
    if not w:
        print("edge_click: no visible window of that name or process"); sys.exit(2)
    rects = read_rects(a.rects); print(f"window {w[2]}x{w[3]}, {len(rects)} buttons")
    if not rects:
        sys.exit(2)
    bad = check(u, w[1], rects, a.log, a.hit, tuple(int(v) for v in a.away.split(",")), a.wait); print("wrong pixels:", bad); sys.exit(bad > 0)


if __name__ == "__main__":
    main()
