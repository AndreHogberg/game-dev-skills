"""Creates a small, complete Unreal C++ project whose rules are a module of their own: contract, numbers, fixed step, seeded chance,
bots, whole-match tests, balance measurement, and a view with debug shapes that can be played (WASD, space). Put your own game in its place.

  python new_rules_project.py Race --out C:/work/Race            a new project (the folder must be empty or missing)
  python new_rules_project.py Race --into C:/work/Existing       only the rules module, into the Source folder of an existing project
  python ue_run.py build C:/work/Race/Race.uproject              then build it
  python ue_run.py test  C:/work/Race/Race.uproject Race.Rules   and let it play itself

The name becomes module, namespace and class prefix: letters and digits, first one a capital. Needs Python 3.9, nothing else.
The template is made for and tested with Unreal 5.9; --engine writes another version into the .uproject."""
import argparse, re, sys
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("name"); g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--out", type=Path); g.add_argument("--into", type=Path); p.add_argument("--engine", default="5.9")
    a = p.parse_args()
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]{1,19}", a.name): sys.exit("the name has to be 2 to 20 letters and digits and begin with a capital, for example Race")
    template = Path(__file__).resolve().parent / "rules_template"
    if not template.is_dir(): sys.exit(f"the folder {template} is missing, it belongs beside this script")
    if a.out:
        target = a.out
        if target.exists() and any(target.iterdir()): sys.exit(f"{target} is not empty, nothing was written")
        files = [f for f in template.rglob("*") if f.is_file()]
    else:
        target = a.into
        if not list(target.glob("*.uproject")): sys.exit(f"{target} has no .uproject file")
        if (target / "Source" / f"{a.name}Rules").exists(): sys.exit(f"{target}/Source/{a.name}Rules exists already, nothing was written")
        files = [f for f in (template / "Source/XgameRules").rglob("*") if f.is_file()]
    def named(text): return text.replace("XGAME", a.name.upper()).replace("Xgame", a.name).replace("XENGINE", a.engine)
    for f in files:
        to = target / named(f.relative_to(template).as_posix()); to.parent.mkdir(parents=True, exist_ok=True)
        to.write_text(named(f.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print(f"{len(files)} files written below {target}")
    if a.into:
        print(f'''Two things are left to do by hand, because they are your files:
  .uproject, "Modules":              {{ "Name": "{a.name}Rules", "Type": "Runtime", "LoadingPhase": "Default" }}
  every *.Target.cs and the .Build.cs of the module that shows the game: add "{a.name}Rules" to the list of modules''')

if __name__ == "__main__": main()
