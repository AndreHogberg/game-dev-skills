"""Runs INSIDE Unreal's Python (written for and tried with 5.9). Turns a folder of pictures, fonts and shader snippets into interface assets with the settings an interface needs.

  UnrealEditor-Cmd.exe My.uproject -run=pythonscript -script="C:/x/unreal_import_ui.py C:/art/ui --to /Game/UI --tile *wood* --linear *noise* --raw *row* *bar*" -unattended -nullrhi
  or put the arguments into the environment variable UI_IMPORT_ARGS (a launcher that swallows script arguments needs that).

*.png          -> T_<name>: interface group, never streamed (else the first look at a screen is blurred), small versions with trilinear reading (else thin edges shimmer when drawn smaller), BC7.
                  --raw: uncompressed, for small nine-slice frames, gradients and mouse pointers (BC7 shows as steps and dirt there). --tile: repeats. --linear: data such as noise, not colour.
*.ttf, *.otf   -> FF_<name>: font face kept in memory, without hinting (hinting makes letters jump while a caption moves or scales).
*.hlsl         -> M_<name>: interface material with a single Custom node that returns float4(rgb, opacity). Its first line is a comment with JSON:
                  // {"scalars": {"Fill": 0.7}, "vectors": {"Hi": [1, 0.1, 0, 1]}, "textures": {"Noise": "/Game/UI/T_noise"}, "linear": ["Noise"], "blend": "TRANSLUCENT"}
                  Always there: UV, T (seconds), VC (tint of the widget, rgb), VA (its opacity). A texture X is read with Texture2DSample(X, XSampler, uv).
                  Materials need a renderer: leave out -nullrhi and add -AllowCommandletRendering when there are any. Pictures and fonts do not.
--only <patterns> takes some of the files. Existing assets of the same name are replaced; nothing is deleted.
A running game or editor on Windows keeps the files it loaded open, and Unreal counts every failed save as an error. So the script asks first who holds the file, tries again for --patience seconds and then ends with an error that names file and program."""
import argparse, ctypes, json, os, shlex, sys, time
from ctypes import wintypes
from fnmatch import fnmatch
from pathlib import Path
import unreal

EAL, AT, MEL = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialEditingLibrary
p = argparse.ArgumentParser(); p.add_argument("folder", type=Path); p.add_argument("--to", default="/Game/UI"); p.add_argument("--patience", type=float, default=120)
for name in ("raw", "tile", "linear", "only"):
    p.add_argument("--" + name, nargs="+", default=[])
given = os.environ.get("UI_IMPORT_ARGS")
a = p.parse_args(shlex.split(given.replace("\\", "/")) if given else sys.argv[1:])
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
late = {}


def fits(name, patterns):
    return any(fnmatch(name.lower(), q.lower()) for q in patterns)


def holders(asset):
    """names of the other programs that have the file of this asset open (Windows Restart Manager)"""
    if sys.platform != "win32":
        return []
    f = os.path.normpath(CONTENT + asset.get_path_name().split(".")[0][len("/Game/"):] + ".uasset")

    class Info(ctypes.Structure):
        _fields_ = [("pid", wintypes.DWORD), ("start", wintypes.FILETIME), ("app", wintypes.WCHAR * 256), ("service", wintypes.WCHAR * 64), ("kind", ctypes.c_int), ("status", wintypes.ULONG), ("session", wintypes.DWORD), ("restart", wintypes.BOOL)]
    rm, h = ctypes.WinDLL("rstrtmgr"), wintypes.DWORD()
    if not os.path.exists(f) or rm.RmStartSession(ctypes.byref(h), 0, ctypes.create_unicode_buffer(64)):
        return []
    try:
        need, room, why, found = wintypes.UINT(0), wintypes.UINT(64), wintypes.DWORD(), (Info * 64)()
        rm.RmRegisterResources(h, 1, (wintypes.LPCWSTR * 1)(f), 0, None, 0, None)
        if rm.RmGetList(h, ctypes.byref(need), ctypes.byref(room), found, ctypes.byref(why)):
            return []
        return [f"{x.app} {x.pid}" for x in found[:room.value] if x.pid != os.getpid()]     # this process holds it too and lets go when it saves
    finally:
        rm.RmEndSession(h)


def save(asset):
    if not holders(asset) and EAL.save_loaded_asset(asset, False):
        return True
    late[asset.get_path_name()] = asset
    return False


def bring(file, name, factory=None):
    t = unreal.AssetImportTask(); t.set_editor_properties(dict(filename=str(file), destination_path=a.to, destination_name=name, automated=True, replace_existing=True, save=False))
    if factory:
        t.set_editor_property("factory", factory)
    AT.import_asset_tasks([t]); asset = unreal.load_asset(f"{a.to}/{name}")
    if not asset:
        raise RuntimeError(f"UI import: Unreal did not take {file}")
    return asset


def texture(f):
    x = bring(f, f.stem if f.stem.startswith("T_") else "T_" + f.stem); wrap = unreal.TextureAddress.TA_WRAP if fits(f.stem, a.tile) else unreal.TextureAddress.TA_CLAMP
    w, h = x.blueprint_get_size_x(), x.blueprint_get_size_y(); two = all(v & (v - 1) == 0 for v in (w, h))
    x.set_editor_properties(dict(
        lod_group=unreal.TextureGroup.TEXTUREGROUP_UI, never_stream=True, srgb=not fits(f.stem, a.linear), address_x=wrap, address_y=wrap, filter=unreal.TextureFilter.TF_TRILINEAR,
        compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON if fits(f.stem, a.raw) else unreal.TextureCompressionSettings.TC_BC7, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE))
    save(x); unreal.log(f"UI texture {x.get_name()} {w}x{h}" + ("" if two else ": no power of two, so it gets no small versions and shimmers when drawn much smaller; pad it to the next power of two"))


def font(f):
    factory = unreal.FontFileImportFactory(); factory.set_editor_property("batch_create_font_asset", unreal.BatchCreateFontAsset.NO)      # without this a dialog asks
    x = bring(f, "FF_" + f.stem.replace("-", "_"), factory); x.set_editor_property("loading_policy", unreal.FontLoadingPolicy.INLINE); x.set_editor_property("hinting", unreal.FontHinting.NONE); save(x); unreal.log(f"UI font {x.get_name()}")


def material(f):
    first, _, code = f.read_text(encoding="utf-8").partition("\n"); head = json.loads(first.strip().lstrip("/").strip() or "{}"); name = f.stem if f.stem.startswith("M_") else "M_" + f.stem; path = f"{a.to}/{name}"
    if EAL.does_asset_exist(path):
        m = unreal.load_asset(path); MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(name, a.to, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_UI); m.set_editor_property("blend_mode", getattr(unreal.BlendMode, "BLEND_" + head.get("blend", "TRANSLUCENT"))); y = [-400]

    def node(kind, height=90, **props):
        e = MEL.create_material_expression(m, kind, -900, y[0]); y[0] += height
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e
    tint = node(unreal.MaterialExpressionVertexColor, 200); wires = [("UV", node(unreal.MaterialExpressionTextureCoordinate), ""), ("T", node(unreal.MaterialExpressionTime), ""), ("VC", tint, ""), ("VA", tint, "A")]
    wires += [(k, node(unreal.MaterialExpressionScalarParameter, parameter_name=k, default_value=float(v)), "") for k, v in head.get("scalars", {}).items()]
    wires += [(k, node(unreal.MaterialExpressionVectorParameter, 200, parameter_name=k, default_value=unreal.LinearColor(*v)), "") for k, v in head.get("vectors", {}).items()]
    for k, v in head.get("textures", {}).items():
        tex = unreal.load_asset(v)
        if not tex:
            raise RuntimeError(f"UI import: {f.name} wants the texture {v}, which does not exist")
        kind = unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR if k in head.get("linear", []) else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR       # must agree with the srgb switch of the texture, or the material does not compile
        wires.append((k, node(unreal.MaterialExpressionTextureObjectParameter, 200, parameter_name=k, texture=tex, sampler_type=kind), ""))
    pins = []
    for k, _, _ in wires:
        pin = unreal.CustomInput(); pin.set_editor_property("input_name", k); pins.append(pin)
    custom = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -350, 0); custom.set_editor_properties(dict(inputs=pins, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT4, code=code.strip(), description=name))
    for k, e, out in wires:
        if not MEL.connect_material_expressions(e, out, custom, k):
            raise RuntimeError(f"UI import: {f.name}, the input {k} could not be connected")
    for row, (on, target) in enumerate(((dict(r=True, g=True, b=True, a=False), unreal.MaterialProperty.MP_EMISSIVE_COLOR), (dict(r=False, g=False, b=False, a=True), unreal.MaterialProperty.MP_OPACITY))):
        mask = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -120, row * 120); mask.set_editor_properties(on); MEL.connect_material_expressions(custom, "", mask, ""); MEL.connect_material_property(mask, "", target)
    MEL.recompile_material(m); cost = MEL.get_statistics(m).num_pixel_shader_instructions        # recompiling only starts the work; asking for the cost waits for it, and 5.9 raises here with file, line and reason when the shader has a mistake
    if not cost:
        raise RuntimeError(f"UI import: {f.name} costs nothing, so it was not compiled; is this run without a renderer (-nullrhi)?")
    save(m); unreal.log(f"UI material {name}: {cost} instructions per pixel")


if not a.folder.is_dir():
    raise RuntimeError(f"UI import: no such folder: {a.folder}")
count = 0
for ends, take in (((".png",), texture), ((".ttf", ".otf"), font), ((".hlsl",), material)):         # materials last, they may use the new textures
    for f in sorted(a.folder.iterdir()):
        if f.suffix.lower() in ends and (not a.only or fits(f.stem, a.only)):
            take(f); count += 1
end = time.time() + a.patience
while late and time.time() < end:
    unreal.log(f"UI import: {len(late)} not saved yet, the file is open in another program; trying again"); time.sleep(5)
    for key, asset in list(late.items()):
        if save(asset):
            del late[key]
if late:
    who = sorted({h for x in late.values() for h in holders(x)}) or ["no program Windows knows of"]
    raise RuntimeError(f"UI import: NOT SAVED: {', '.join(sorted(k.split('.')[-1] for k in late))}; open in: {', '.join(who)}. Close it and run this again")
unreal.log(f"UI import done: {count} files into {a.to}")
