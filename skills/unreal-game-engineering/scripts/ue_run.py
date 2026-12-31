"""Builds, tests and runs an Unreal C++ project from scripts, without the editor's window, and ends with ONE line that says how it went.

  python ue_run.py build Race.uproject                          compile the editor modules        -> BUILD OK / BUILD FAILED: <first error>
  python ue_run.py build Race.uproject --target Race            compile another target, here the game itself
  python ue_run.py test  Race.uproject Race.Rules               automation tests by the beginning of their names, several joined with +
                                                                -> TESTS OK: 5 passed / TESTS FAILED: 1 of 5: <names>
  python ue_run.py test  Race.uproject Race.Rules.Balance -- -RulesMatches=1000        what follows -- goes to the engine
  python ue_run.py py    Race.uproject import_things.py a b     a Python script in the editor; a b arrive as JSON in the variable UE_RUN_ARGS   -> SCRIPT OK / FAILED
  python ue_run.py game  Race.uproject --seconds 30 -- -Seed=7  the game off-screen and silent, ended after so long          -> GAME OK / GAME FAILED

Exit code 0 only if it worked. The last line says the same, because a pipe (... | tail) hides the exit code. The whole log is named above it.

  --engine DIR    otherwise the variable UE_ROOT, otherwise what the .uproject asks for
  --jobs N        compilers at once (each takes 1 to 2 GB of memory)      --low   lowest priority, for long measurements beside other work
  --timeout S     default 3600                                            --render   for py: with the graphics card (scene captures); for game: always
  --res WxH       size of the game's picture, default 1280x720            --sound    let the game be heard

What it takes care of: only one build of a project at a time; modules that a running editor keeps open are moved aside so that the linker can write;
if a build fails halfway, the modules from before are put back, so that they fit together; if this script is killed, the program it started ends too.
Windows only, made for and tested with Unreal 5.9 and Python 3.9 or later. Needs the engine with a C++ toolchain, installs nothing."""
import argparse, collections, ctypes, json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
if os.name != "nt": sys.exit("this script is for Windows; on Linux and Mac the same programs lie in Engine/Build/BatchFiles/<system> and Engine/Binaries/<system>")
import msvcrt, winreg
K = ctypes.WinDLL("kernel32", use_last_error=True); K.CreateJobObjectW.restype = K.CreateFileW.restype = ctypes.c_void_p
IDLE, BELOW_NORMAL = 0x40, 0x4000

def stop(text): sys.exit(f"[ue_run] {text}")

def find_project(p):
    p = p.resolve(); found = sorted(p.glob("*.uproject")) if p.is_dir() else [p]
    if len(found) != 1 or not found[0].is_file() or found[0].suffix != ".uproject": stop(f"{p}: name one .uproject file")
    return found[0]

def find_engine(project, said):
    wish = json.loads(project.read_text(encoding="utf-8-sig")).get("EngineAssociation", ""); tried = []
    def places():
        if said: yield said; return
        if os.environ.get("UE_ROOT"): yield os.environ["UE_ROOT"]; return
        for root, key, name in ((winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\EpicGames\Unreal Engine\{wish}", "InstalledDirectory"), (winreg.HKEY_CURRENT_USER, r"Software\Epic Games\Unreal Engine\Builds", wish)):
            try:
                with winreg.OpenKey(root, key) as k: yield winreg.QueryValueEx(k, name)[0]
            except OSError: pass
        yield rf"C:\Program Files\Epic Games\UE_{wish}"
    for d in places():
        if (Path(d) / "Engine/Build/BatchFiles/Build.bat").is_file(): return Path(d)
        tried.append(str(d))
    stop(f"no engine '{wish}' found (looked in {', '.join(tried)}). Say --engine <folder that contains Engine>")

class Job:
    """Ends the started program when this script is gone, for whatever reason. deep: also what that program starts (for a .bat); an editor's helpers, such as the shared shader cache, stay."""
    def __init__(s, process, deep):
        class Basic(ctypes.Structure): _fields_ = [("a", ctypes.c_int64 * 2), ("flags", ctypes.c_uint32), ("b", ctypes.c_size_t * 2), ("c", ctypes.c_uint32), ("d", ctypes.c_size_t), ("e", ctypes.c_uint32 * 2)]
        class Limits(ctypes.Structure): _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("mem", ctypes.c_size_t * 4)]
        s.limits = Limits(); s.handle = ctypes.c_void_p(K.CreateJobObjectW(None, None)); s.set(0x2000 if deep else 0x3000); K.AssignProcessToJobObject(s.handle, ctypes.c_void_p(int(process._handle)))
    def set(s, flags): s.limits.basic.flags = flags; K.SetInformationJobObject(s.handle, 9, ctypes.byref(s.limits), ctypes.sizeof(s.limits))
    def release(s): s.set(0); K.CloseHandle(s.handle)

def launch(cmd, env=None, seconds=3600, flags=BELOW_NORMAL, show=lambda line: False):
    """(exit code, all lines, whether the time ran out)"""
    late = []; lines = []
    p = subprocess.Popen([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", env=env, creationflags=flags)
    job = Job(p, str(cmd[0]).lower().endswith(".bat"))
    def end(): late.append(1); subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    timer = threading.Timer(seconds, end); timer.start()
    try:
        for l in p.stdout:
            lines.append(l.rstrip())
            if show(l): print(l.rstrip()[:500], flush=True)
        return p.wait(), lines, bool(late)
    finally: timer.cancel(); p.poll() is None and p.kill(); job.release()

# ------------------------------------------------------------------ build
class OnlyOne:
    """A lock that Windows itself gives back when its owner dies, so it can never be left behind."""
    def __init__(s, file): file.parent.mkdir(parents=True, exist_ok=True); s.f = open(file, "a+")
    def __enter__(s):
        said = False
        while True:
            try: s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_NBLCK, 1); return s
            except OSError: said or print("[ue_run] waiting for another build of this project", flush=True); said = True; time.sleep(1)
    def __exit__(s, *_): s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_UNLCK, 1); s.f.close()

def copy_exactly(a, b):
    """Also the time of creation: UnrealBuildTool takes the later of 'created' and 'written' as the age, so an old module in a fresh copy looks new and is never linked again."""
    shutil.copy2(a, b); t = ctypes.c_uint64(a.stat().st_mtime_ns // 100 + 116444736000000000)
    h = ctypes.c_void_p(K.CreateFileW(str(b), 0x100, 7, None, 3, 0x80, None)); ok = h.value != ctypes.c_void_p(-1).value and K.SetFileTime(h, ctypes.byref(t), None, None); K.CloseHandle(h)
    if not ok: raise OSError(f"cannot set the time of {b}")

def our_modules(project):
    names = [m["Name"] for m in json.loads(project.read_text(encoding="utf-8-sig")).get("Modules", [])]
    return [f for n in names for e in ("dll", "pdb") for f in [project.parent / f"Binaries/Win64/UnrealEditor-{n}.{e}"] if f.exists()]

def make_room(project, work):
    """An open module cannot be overwritten, but Windows lets it be renamed. Whoever has it open keeps the old one; an equal copy takes its place for the linker."""
    for old in work.glob("open_*"): shutil.rmtree(old, ignore_errors=True)
    aside = work / f"open_{time.time_ns()}"
    for f in our_modules(project):
        try: open(f, "r+b").close(); continue
        except PermissionError: pass
        aside.mkdir(parents=True, exist_ok=True)
        try: f.rename(aside / f.name)
        except OSError as e: print(f"[ue_run] {f.name} is open elsewhere and cannot be moved: {e}", flush=True); continue
        copy_exactly(aside / f.name, f); print(f"[ue_run] {f.name} is open in a running program, which keeps the old one until it is started again", flush=True)

def build(o, project, engine):
    work = project.parent / "Saved/ue_run"; editor = not o.target or o.target.endswith("Editor"); target = o.target
    if not target:
        found = [t.name[:-10] for t in (project.parent / "Source").glob("*Editor.Target.cs")]
        if len(found) != 1: stop(f"{project.parent / 'Source'} has {len(found)} *Editor.Target.cs; say --target <name>")
        target = found[0]
    with OnlyOne(work / "build.lock"):
        before = work / "before"; kept = {}
        if editor:
            make_room(project, work); shutil.rmtree(before, ignore_errors=True); before.mkdir(parents=True, exist_ok=True)
            for f in our_modules(project): shutil.copy2(f, before / f.name); kept[f] = f.stat().st_mtime_ns
        seen = set()
        def show(l):
            k = l.strip(); hit = re.search(r"\b(error|warning)\b[ :]", l) and k not in seen; seen.add(k); return hit
        cmd = [engine / "Engine/Build/BatchFiles/Build.bat", target, "Win64", o.config, f"-Project={project}", "-WaitMutex", "-NoHotReloadFromIDE", *([f"-MaxParallelActions={o.jobs}"] if o.jobs else []), *o.more]
        began = time.time(); rc, lines, late = launch(cmd, seconds=o.timeout, flags=IDLE if o.low else BELOW_NORMAL, show=show)
        failed = work / "last_build_failed.txt"
        if rc == 0:
            if editor: failed.unlink(missing_ok=True)
            print(f"BUILD OK ({target}, {time.time() - began:.0f} s)"); return 0
        if editor:
            changed = [f for f in our_modules(project) if kept.get(f) != f.stat().st_mtime_ns]
            for f in changed: copy_exactly(before / f.name, f) if f in kept else f.unlink()
            if changed: print(f"[ue_run] {len(changed)} files had been linked already; the ones from before are back, because modules of different builds crash at random")
            failed.write_text(time.strftime("%Y-%m-%d %H:%M"))
        errors = [l.strip() for l in lines if re.search(r"\berror\b[ :]", l)]
        if not errors: print("\n".join(lines[-40:]))
        why = f"no end after {o.timeout} s" if late else errors[0][:400] if errors else "see the lines above"
        if any("LNK1104" in e for e in errors): why += "  (a file that has to be written is open in another program: an editor or game that still runs?)"
        print(f"BUILD FAILED: {why}"); return rc or 1

# ------------------------------------------------------------------ runs
def engine_run(o, project, engine, name, args, env=None, seconds=None, flags=BELOW_NORMAL, show=lambda l: False):
    log = project.parent / "Saved/Logs" / f"{name}-{os.getpid()}.log"; log.parent.mkdir(parents=True, exist_ok=True)
    failed = project.parent / "Saved/ue_run/last_build_failed.txt"
    if failed.exists(): print(f"[ue_run] careful: the build of {failed.read_text()} failed, so this shows the game as it was before", flush=True)
    # without the variable the editor asks at every start which phone kits are installed, through the build tool, and waits there while anybody compiles
    env = {"UE_SKIP_UBT_SDK_SETUP": "1", **(env or os.environ)}
    exe = engine / "Engine/Binaries/Win64" / ("UnrealEditor.exe" if name == "game" else "UnrealEditor-Cmd.exe")
    rc, lines, late = launch([exe, project, *args, "-unattended", f"-abslog={log}", "-stdout", "-FullStdOutLogOutput", *o.more], env, seconds or o.timeout, IDLE if o.low else flags, show)
    print(f"[ue_run] log: {log}"); return rc, lines, late

def crash(lines):
    """the first line of a crash and the one after it, or nothing"""
    for i, l in enumerate(lines):
        if re.search(r"Fatal error|Assertion failed|Unhandled Exception|LowLevelFatalError", l): return " ".join(x.split("]", 2)[-1].strip() for x in lines[i:i + 2])[:400]
    return ""

def test(o, project, engine):
    passed = []; bad = []; count = 0; inside = None
    rc, lines, late = engine_run(o, project, engine, "test", ["-nullrhi", "-nosound", f"-ExecCmds=Automation RunTests {o.what};Quit"])
    for l in lines:
        if m := re.search(r"Found (\d+) automation tests", l): count = int(m[1])
        elif m := re.search(r"Test Completed\. Result=\{(\w+)\} .*Path=\{(.*?)\}", l): (passed if m[1].startswith("Success") else bad).append(m[2])
        elif "LogAutomationController: BeginEvents: " in l: inside = l.split("BeginEvents: ")[1]; print(f"\n{'ok    ' if inside in passed else 'FAILED'} {inside}")
        elif "LogAutomationController: EndEvents: " in l: inside = None
        elif inside: print("       " + re.sub(r"^\[[^\]]*\]\[[^\]]*\]LogAutomationController: ", "", l)[:600])
    quiet = [p for p in passed if not any(f"BeginEvents: {p}" in l for l in lines)]
    if quiet: print("\nok     " + "\nok     ".join(quiet))
    print()
    if c := crash(lines): print(f"TESTS FAILED: the program crashed: {c}"); return 1
    if late: print(f"TESTS FAILED: no end after {o.timeout} s"); return 1
    if bad: print(f"TESTS FAILED: {len(bad)} of {len(bad) + len(passed)}: {', '.join(bad)}"); return 1
    if not passed: print(f"TESTS FAILED: no test begins with '{o.what}'. Is the module in the .uproject, and built?"); return 1
    if len(passed) < count: print(f"TESTS FAILED: {count} were found but only {len(passed)} ran to their end"); return 1
    print(f"TESTS OK: {len(passed)} passed"); return 0

def py(o, project, engine):
    script = Path(o.what).resolve()
    if not script.is_file(): stop(f"{script} does not exist")
    env = dict(os.environ, UE_RUN_ARGS=json.dumps(o.args)); how = ["-AllowCommandletRendering", "-RenderOffScreen"] if o.render else ["-nullrhi"]
    on = []
    def show(l):
        """only what comes between the script's first and last line; the engine's own start-up scripts talk a lot"""
        if "Running Python script:" in l: on.append(1); return False
        if "LogPythonScriptCommandlet: " in l: on.clear()
        return on and "LogPython: " in l
    rc, lines, late = engine_run(o, project, engine, "py", ["-run=pythonscript", f"-script={script.as_posix()}", "-nosound", *how], env, show=show)
    errors = [l for l in lines if "LogPython: Error" in l]
    if rc or late or errors: print(f"SCRIPT FAILED: {crash(lines) or (f'no end after {o.timeout} s' if late else re.sub(r'^.*LogPython: Error: ', '', errors[-1]) if errors else f'exit code {rc}')}"); return rc or 1
    print("SCRIPT OK"); return 0

def game(o, project, engine):
    w, _, h = o.res.partition("x"); project_log = re.compile(r"Log(" + "|".join(re.escape(m["Name"]) for m in json.loads(project.read_text(encoding="utf-8-sig")).get("Modules", [])) + r"\w*): ")
    how = ["-game", "-Windowed", f"-ResX={w}", f"-ResY={h}", "-ForceRes", "-RenderOffscreen", *([] if o.sound else ["-nosound"])]
    rc, lines, late = engine_run(o, project, engine, "game", how, seconds=o.seconds, show=lambda l: project_log.search(l) or "Error: " in l)
    if c := crash(lines): print(f"GAME FAILED: {c}"); return 1
    if rc and not late: print(f"GAME FAILED: exit code {rc}"); return rc
    if not any("Engine is initialized" in l for l in lines): print(f"GAME FAILED: it had not even started after {o.seconds} s; give it more with --seconds"); return 1
    print(f"GAME OK: {'ended after the ' + str(o.seconds) + ' s it was given (loading counts)' if late else 'it ended itself'}, {sum('Error: ' in l for l in lines)} lines with errors"); return 0

def main():
    argv = sys.argv[1:]; more = argv[argv.index("--") + 1:] if "--" in argv else []; argv = argv[:argv.index("--")] if "--" in argv else argv
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("do", choices=["build", "test", "py", "game"]); p.add_argument("project", type=Path)
    p.add_argument("what", nargs="?", default=""); p.add_argument("args", nargs="*"); p.add_argument("--engine"); p.add_argument("--target"); p.add_argument("--config", default="Development"); p.add_argument("--jobs", type=int)
    p.add_argument("--timeout", type=int, default=3600); p.add_argument("--seconds", type=int, default=60); p.add_argument("--res", default="1280x720")
    for flag in ("--low", "--render", "--sound"): p.add_argument(flag, action="store_true")
    o = p.parse_args(argv); o.more = more; project = find_project(o.project)
    if o.do in ("test", "py") and not o.what: stop(f"{o.do}: say which {'tests' if o.do == 'test' else 'script'}")
    try: return {"build": build, "test": test, "py": py, "game": game}[o.do](o, project, find_engine(project, o.engine))
    except KeyboardInterrupt: print(f"{o.do.upper()} FAILED: interrupted"); return 1

if __name__ == "__main__": sys.exit(main())
