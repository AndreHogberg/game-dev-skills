"""Compiles the .cpp files of one Unreal module without building: finds errors in seconds, writes nothing into the project, disturbs nobody.
Good before a real build when that is slow, shared or waits in a queue.

  python check_compile.py C:/work/Race/Race.uproject RaceRules              every file of the module
  python check_compile.py C:/work/Race/Race.uproject RaceRules Match Bot    only files with these words in the name

It repeats the compiler calls of the last real build (the .rsp files in Intermediate), with the outputs sent to a temporary folder. So the module
has to have been built once, a file that is new since then is only named, and nothing is linked: a missing definition or a missing API macro shows
only in the real build. Needs ue_run.py beside it. Windows with the Microsoft compiler, Unreal 5.9. Exit code 0 = no errors."""
import argparse, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if os.name != "nt": sys.exit("this script is for Windows and the Microsoft compiler")
from ue_run import find_engine, find_project # lies beside this script

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", type=Path); p.add_argument("module"); p.add_argument("words", nargs="*"); p.add_argument("--jobs", type=int, default=4); p.add_argument("--engine")
    o = p.parse_args(); project = find_project(o.project); root = project.parent; source_dir = find_engine(project, o.engine) / "Engine/Source" # the paths in the calls count from there
    made = root / f"Intermediate/Build/Win64/x64/UnrealEditor/Development/{o.module}"; found = sorted(made.glob("*.cpp.obj.rsp"))
    if not found: sys.exit(f"{made} has no compiler calls. Build the editor target once, then this works")
    shared = "\n".join(f.read_text(encoding="utf-8-sig") for f in made.glob("*.Shared.rsp"))
    tools = re.search(r'"([^"]*/VC/Tools/MSVC/[^/"]+)/', shared, re.I)
    cl = Path(tools[1]) / "bin/Hostx64/x64/cl.exe" if tools else None
    if not cl or not cl.exists(): sys.exit(f"cannot find the compiler that the last build used ({cl or 'no path in ' + str(made)})")
    known = set(); todo = []
    for r in found:
        text = r.read_text(encoding="utf-8-sig"); source = Path(re.match(r'\s*"([^"]+)"', text)[1]); inside = [source]
        if source.name.startswith("Module."): inside = [Path(x) for x in re.findall(r'#include "([^"]+)"', source.read_text(encoding="utf-8-sig"))] if source.exists() else []
        inside = [f for f in inside if f.exists()]; known |= {f.name.lower() for f in inside}
        if inside and (not o.words or any(w.lower() in f.name.lower() for w in o.words for f in inside)): todo.append((r, text))
    new = [f.name for f in (root / "Source").rglob("*.cpp") if f"/{o.module}/" in f.as_posix() and f.name.lower() not in known]
    if new: print("new since the last build, not checked:", ", ".join(new))
    if not todo: sys.exit("nothing to check")
    with tempfile.TemporaryDirectory(prefix="check_compile_") as tmp:
        def one(job):
            r, text = job; text = re.sub(r'/(Fo|experimental:log |sourceDependencies )"[^"]*/([^"/]*)"', lambda m: f'/{m[1]}"{Path(tmp).as_posix()}/{m[2]}"', text); f = Path(tmp) / r.name; f.write_text(text, encoding="utf-8")
            q = subprocess.run([str(cl), "@" + str(f)], cwd=source_dir, capture_output=True, text=True, errors="replace", creationflags=0x4000)
            return r.name[:-8], q.returncode, list(dict.fromkeys(l.strip() for l in (q.stdout + q.stderr).splitlines() if re.search(r"\b(error|warning)\b", l)))
        bad = 0
        with ThreadPoolExecutor(o.jobs) as pool:
            for name, rc, lines in pool.map(one, todo): bad += rc != 0; print("ok     " if rc == 0 else "FAILED ", name); [print("    ", l[:400]) for l in lines[:12]]
    print(f"{'CHECK OK' if not bad else 'CHECK FAILED'}: {len(todo) - bad} of {len(todo)} files compile"); return 1 if bad else 0

if __name__ == "__main__": sys.exit(main())
