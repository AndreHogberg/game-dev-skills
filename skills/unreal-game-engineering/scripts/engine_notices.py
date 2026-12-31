"""Which software by others is inside my packaged Unreal game, and what do their licences ask me to include? Collected from facts, not from memory.

  python engine_notices.py C:/work/Race/Race.uproject --package C:/work/Race/Dist/Windows --out C:/work/Race/Dist/Windows/Licences

Writes into the folder --out:   "Unreal Engine - third-party software.txt"   names, licence texts, notices: this goes to the players
Writes beside it:               <out>_report.md                              where each text came from, and what could NOT be found: this is for you

Where the list comes from
  1. what the linker put into the program: every library and every engine module in its .rsp file (so the target has to have been built on this computer)
  2. the DLLs in the package
  3. the engine's own files in the package (fonts, tables), from the packager's manifests, and the engine's shaders
Epic keeps a record (.tps) beside nearly every piece that is not its own. It names the licence text, or another record, or nothing. Where a record leads to no text, the
notice at the head of the source file counts. Notices are collected from all linked modules anyway, because some borrowed code has no record at all.

  --config C      Shipping (default), Development, ...
  --engine DIR    otherwise the variable UE_ROOT, otherwise what the .uproject asks for
  --texts FILE    a JSON table for what the report could not find: {"part of the record's path or name": "file with the text, or a path below Engine/"}

Rather too much than too little: a module that is linked may use its library only in part. It finds nothing about plugins from a shop, your fonts, sounds and models; list those
yourself. It is a collection, not legal advice. Exit code 0: every record has a text; 1: something is left, see the report. Made with Unreal 5.9 on Windows, Python 3.9, installs nothing."""
import argparse, html, json, re, sys
from pathlib import Path

OTHER_SYSTEMS = {"android", "ios", "mac", "macos", "apple", "linux", "linuxarm64", "unix", "tvos", "visionos", "androidpermission"}
EPICS_OWN = {"OodleDataCompression", "OodleNetwork", "BinkAudioDecoder", "RadAudioCodec", "UEJpegComp", "UEWavComp"}  # covered by the licence of the engine
CODE = {".h", ".c", ".cpp", ".cc", ".inl", ".ush", ".usf"}
# The text lies somewhere else than the record says. Looked up by hand in 5.9; without effect where the file does not exist. Source files: the notice at their head counts.
KNOWN = {
    "webm/libwebm.tps": "Plugins/Media/WebMMedia/Source/ThirdParty/webm/1.0.0.27/LICENSE.TXT", "AMD_AGS/AGSlib.tps": "Source/ThirdParty/AMD/AMD_AGS/inc/amd_ags.h",
    "IntelExtensionsFramework.tps": "Source/ThirdParty/Intel/ExtensionsFramework/igdext.h", "libpas/libpas.tps": "Source/ThirdParty/libpas/src/libpas/ue_include/bmalloc_heap_ue.h",
    "Kismet/KismetMathLibrary.tps": "Source/ThirdParty/Licenses/Boost_LICENSE.txt", "Containers/flat_hash_map.tps": "Source/ThirdParty/Licenses/Boost_LICENSE.txt",
    "FramePro/FrameProLib.tps": "Source/Runtime/Core/Public/FramePro/FramePro.h", "DroidSans.tps": "Source/ThirdParty/Licenses/AndroidOpenSourceProject_License.txt",
    "SubpixelMorphologicalAntialiasing.tps": "Shaders/Private/SMAA/SMAA.ush"}
BESIDE_THE_PROGRAM = {"tbb12.dll": "Intel/TBB", "tbbmalloc.dll": "Intel/TBB", "directml.dll": "DirectML", "d3d12core.dll": "Windows/AgilitySDK", "d3d12sdklayers.dll": "Windows/AgilitySDK"}

E = TP = TEXTS = None   # Engine, Engine/Source/ThirdParty and its folder Licenses; set in main
TABLE = {}


def plain(s): return re.sub(r"[^a-z0-9]", "", s.lower())
def words(s): return re.sub(r"\W+", " ", s).strip().lower()
def short(p): return p.relative_to(E).as_posix() if E in p.parents else p.name
def foreign(p): return any(x.lower() in OTHER_SYSTEMS for x in (p.relative_to(E) if E in p.parents else p).parts)


def read(f):
    b = f.read_bytes()
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"): return b.decode("utf-16", "replace")
    try: return b.decode("utf-8-sig")
    except UnicodeDecodeError: return b.decode("cp1252", "replace")


def notices(f, epic=False):
    """the comments in a source file that say whose it is, if that is not Epic"""
    if f.stat().st_size > 3_000_000: return []
    text = read(f).replace("\r\n", "\n")
    if not re.search("copyright", text, re.I): return []
    out = []
    for m in re.finditer(r"/\*.*?\*/|(?:^[ \t]*//[^\n]*(?:\n|\Z))+", text, re.S | re.M):
        lines = [l for l in m[0].split("\n") if epic or not re.search(r"Copyright.*Epic Games", l)]
        if re.search(r"copyright\s*(\(c\)|c\s|©|:|\d{4}|contributors|google|microsoft|nvidia)", "\n".join(lines), re.I):
            out.append("\n".join(re.sub(r"^\s*(/\*+|\*+/|\*+|//+|\|\*)? ?|\s*(\*+/|\*\|)?\s*$", "", l) for l in lines).strip())
    return out


class Record:
    """one .tps file. Read with patterns, because some of them are not valid XML"""
    def __init__(self, f, deep=True):
        text = read(f)
        field = lambda n: html.unescape((re.search(rf"<{n}>(.*?)<", text, re.S) or ["", ""])[1]).strip()
        self.file, self.name, self.url, self.notes, self.said = f, field("Name") or f.stem, field("Eula"), field("Notification"), field("LicenseFolder")
        if "onnxruntime" in f.as_posix().lower():  # there <Name> is a person, and the software stands in a comment
            self.name = (re.search(r"Software Name:[ \t]*(\S[^\n\r]*)", text) or ["", self.name])[1].strip()
        self.text, self.origin = self.find(deep)

    def find(self, deep):
        place = short(self.file)
        for key, value in TABLE.items():
            if key.lower() in place.lower() or key.lower() == self.name.lower():
                p = Path(value) if Path(value).is_file() else E / value
                if p.is_file():
                    text = "\n\n".join([n for n in notices(p, True) if len(n) > 200 or "SPDX" in n][:1]) if p.suffix in CODE else read(p)
                    if text: return text, short(p)
        if len(self.notes) > 400 and re.search("Redistribution|Copyright", self.notes): return self.notes, place
        said = self.said.strip("/\\ ")
        there = next((q for q in (E.parent / said, E / said) if said and q.exists()), TEXTS)
        if there.is_file() and there.suffix.lower() in ("", ".txt", ".license", ".licence", ".lic"): return read(there), short(there)
        own = lambda f: plain(re.sub(r"[_. ]*licen[sc]e.*|_v?ort\.|_notice.*", "", f.stem, flags=re.I))
        for folder in dict.fromkeys(d for d in (there, TEXTS, self.file.parent) if d.is_dir()):
            files = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() not in (".tps", ".pdf", ".docx") and re.search(r"licen[sc]e|copying|notice", f.name, re.I)]
            for want in filter(None, (plain(self.file.stem), plain(self.name))):
                hit = [f for f in files if want in (own(f), plain(f.stem))] or [f for f in files if len(own(f)) > 3 and own(f) == re.sub(r"v?\d+$", "", want)]
                if not hit:  # "Name_v1.2.3 (something).license": the version of this folder, otherwise the newest file
                    hit = sorted((f for f in files if plain(re.sub(r"_v\d[\w.]*( \(.*\))?(_licen[sc]e)?$", "", f.stem, flags=re.I)) == want), key=lambda f: (self.file.parent.name in f.name, f.name), reverse=True)
                if hit: return read(hit[0]), short(hit[0])
        for f in self.file.parent.iterdir():
            if f.name.upper() in ("LICENSE", "LICENSE.TXT", "COPYING"): return read(f), short(f)
        other = re.search(r"Redirect:\s*(\S+)", self.notes)
        if other and deep:
            q = (self.file.parent / other[1]).resolve()
            for f in [q] if q.is_file() else sorted(q.glob("*.tps")) if q.is_dir() else []:
                r = Record(f, False)
                if r.text:
                    if self.name == self.file.stem: self.name = r.name
                    self.url = self.url or r.url
                    return r.text, r.origin
        for f in self.file.parent.iterdir():
            if f.stem.lower() == self.file.stem.lower() and f.suffix in CODE and notices(f): return "\n\n".join(notices(f)), short(f)
        return None, None


SEEN = {}
def records(folder):
    if folder not in SEEN: SEEN[folder] = [Record(f) for f in sorted(folder.rglob("*.tps")) if not foreign(f)] if folder.is_dir() and E in folder.parents else []
    return SEEN[folder]


def above(p):
    """the records of the nearest folder above a library, but never higher than the folder of that one software"""
    for d in p.parents:
        if "ThirdParty" not in d.parts or d.name == "ThirdParty" or d.parent.name == "ThirdParty" and d.name == "Windows": return []
        if records(d): return records(d)
    return []


def collect(project, config, package):
    found, loose, unknown = {}, {}, {}   # record -> (record, uses);  notice -> (notice, files);  what has no record -> why it is here
    rsps = sorted(project.parent.glob(f"Intermediate/Build/Win64/**/{config}/*.exe.rsp"), key=lambda f: f.stat().st_mtime)
    if not rsps: sys.exit(f"no linker file (*.exe.rsp) for {config} below {project.parent / 'Intermediate/Build/Win64'}: build the game with this configuration here first")
    rsp = rsps[-1].read_text(encoding="utf-8", errors="replace")

    def take(rs, use):
        for r in rs: found.setdefault(r.file, (r, []))[1].append(use)

    for l in sorted(set(re.findall(r'"([^"\n]+\.lib)"', rsp))):
        p = Path(l) if re.match(r"[A-Za-z]:", l) else (E / "Source" / l).resolve()
        if E not in p.parents or p.parent == E / "Source" or TP / "Windows/DirectX" in p.parents or EPICS_OWN & set(p.parts): continue  # import libraries of Windows only name functions
        rs = above(p)
        if rs: take(rs, p.name)
        else: unknown.setdefault(short(p), "linked library")

    folders = {f.name[:-9].lower(): f.parent for t in ("Source", "Plugins") if (E / t).is_dir() for f in (E / t).rglob("*.Build.cs")}
    modules = sorted({m.lower() for m in re.findall(rf"[\\/]{config}[\\/]([^\\/\"]+)[\\/]", rsp)} & set(folders))
    for m in modules: take(records(folders[m]), f"module {m}")

    for f in sorted(package.rglob("*.dll")) if package else []:
        parts = f.relative_to(package).parts
        rs = records(TP / BESIDE_THE_PROGRAM[f.name.lower()]) if f.name.lower() in BESIDE_THE_PROGRAM else above(E.parent / Path(*parts))
        if not rs and "ThirdParty" in parts and parts[parts.index("ThirdParty") + 1] != "Windows": rs = records(TP / parts[parts.index("ThirdParty") + 1])
        if not rs and "onnxruntime" in f.name.lower(): rs = records(E / "Plugins/NNE/NNERuntimeORT/Source/ThirdParty/Onnxruntime")
        if rs: take(rs, f.name)
        else: unknown.setdefault("/".join(parts), "DLL in the package")

    lists = sorted((project.parent / "Saved/StagedBuilds").glob("*/Manifest_*Files_*.txt"))
    for d in sorted({Path(l.split("\t")[0]).parent.as_posix() for f in lists for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if l.startswith(("Engine/Content", "Engine/Plugins"))}):
        if (E.parent / d).is_dir(): take([Record(f) for f in sorted((E.parent / d).glob("*.tps"))], d)
    take(records(E / "Shaders"), "shaders")

    covered = {r.file.parent for r, _ in found.values() if r.text and "ThirdParty" in r.file.parts and r.file.parent.name != "ThirdParty"}  # their files say the same again
    for d in [folders[m] for m in modules] + [E / "Shaders"]:
        for f in sorted(d.rglob("*")) if d.is_dir() else []:
            if f.suffix.lower() in CODE and f.is_file() and not foreign(f) and not covered & set(f.parents):
                for n in notices(f): loose.setdefault(words(n), (n, []))[1].append(short(f))
    return found, loose, unknown, len(lists), rsps[-1]


def main():
    global E, TP, TEXTS
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", type=Path); p.add_argument("--package", type=Path); p.add_argument("--out", type=Path, required=True)
    p.add_argument("--config", default="Shipping"); p.add_argument("--engine"); p.add_argument("--texts", type=Path)
    o = p.parse_args(); project = o.project.resolve()
    if o.engine: E = Path(o.engine).resolve() / "Engine"
    else:
        from ue_run import find_engine  # lies beside this script
        E = Path(find_engine(project, None)).resolve() / "Engine"
    TP = E / "Source/ThirdParty"; TEXTS = TP / "Licenses"
    if not TP.is_dir(): sys.exit(f"{TP} does not exist: is this the folder that contains Engine?")
    if o.package and not o.package.is_dir(): sys.exit(f"{o.package} does not exist")
    if o.texts:  # paths in the table count from the table's own folder first
        TABLE.update({k: str(o.texts.resolve().parent / v) if (o.texts.resolve().parent / v).is_file() else v for k, v in json.loads(o.texts.read_text(encoding="utf-8")).items()})
    TABLE.update({k: v for k, v in KNOWN.items() if k not in TABLE})
    found, loose, unknown, lists, rsp = collect(project, o.config, o.package.resolve() if o.package else None)

    texts, without = {}, []
    for r, uses in found.values():
        if r.text: texts.setdefault(words(r.text), (r.text.replace("\r\n", "\n").strip(), []))[1].append((r, uses))
        else: without.append((r, uses))
    groups = sorted(texts.values(), key=lambda g: g[1][0][0].name.lower()); all_texts = " ".join(texts)
    rest = sorted(((n, fs) for k, (n, fs) in loose.items() if k not in all_texts), key=lambda x: x[1][0].lower())
    names = sorted({r.name for _, rs in groups for r, _ in rs}, key=str.lower); line = "=" * 100
    title = lambda rs: "\n".join(dict.fromkeys(r.name + (f"  ({r.url})" if r.url.startswith("http") else "") for r, _ in rs))
    o.out.mkdir(parents=True, exist_ok=True); target = o.out / "Unreal Engine - third-party software.txt"
    target.write_text("This game is made with Unreal Engine, which contains software by others. Here are the licence texts of what is, or may be, part of this game,\nand after them the notices from the engine's source code.\n\n"
        + "\n".join("  " + n for n in names) + "\n\n\n" + "\n\n".join(f"{line}\n{title(rs)}\n{line}\n\n{t}\n" for t, rs in groups)
        + f"\n\n{line}\nNotices in the source code of the engine\n{line}\n\n" + ("\n\n" + "-" * 60 + "\n\n").join(n for n, _ in rest) + "\n", encoding="utf-8")
    uses_ = lambda u: ", ".join(dict.fromkeys(u))[:140]; report = o.out.parent / (o.out.name + "_report.md")
    report.write_text("# Third-party software in the package\n\n"
        + ("" if o.package else "**No package was named, so its DLLs were not looked at.**\n\n") + ("" if lists else "**No manifests in Saved/StagedBuilds, so fonts and tables of the engine were not looked at.**\n\n")
        + "## No record in the engine folder: find out by hand\n\n" + "".join(f"- {k} ({v})\n" for k, v in sorted(unknown.items()))
        + "\n## A record without a licence text: look at the address, then use --texts\n\n" + "".join(f"- {r.name}: {short(r.file)}; says: {r.url or 'nothing'} ({uses_(u)})\n" for r, u in without)
        + "\n## In the file\n\n" + "".join(f"- {r.name}: {r.origin} ({uses_(u)})\n" for _, rs in groups for r, u in rs)
        + "\n## Notices from the source code, in the file\n\n" + "".join(f"- {fs[0]}" + (f" and {len(fs) - 1} more" if len(fs) > 1 else "") + "\n" for _, fs in rest), encoding="utf-8")
    print(f"read {rsp}\n{len(names)} pieces of software with {len(groups)} different texts, {len(rest)} more notices from the source code -> {target}")
    print(f"NOT FOUND: {len(unknown)} without a record, {len(without)} records without a text -> {report}" if unknown or without else f"COMPLETE: every record has a text -> {report}")
    return 1 if unknown or without else 0


if __name__ == "__main__": sys.exit(main())
