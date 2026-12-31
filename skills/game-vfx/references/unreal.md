# Effects in Unreal

Contents: 1 Niagara, own player, or both · 2 A player for effects as data · 3 Niagara systems by script · 4 Materials by script · 5 Decals ·
6 Brightness · 7 First use and hitches · 8 Files, cooking, running games · 9 Test modes · 10 Traps

All of it seen in Unreal 5.9 on Windows, forward from an ordinary C++ project. Names change between versions; if one is missing, search the engine source. Building and running without the editor window: skill `unreal-game-engineering`.

## 1 Niagara, own player, or both

| | Niagara | Small player of your own (one component that draws all sprites and ribbons) |
|---|---|---|
| Good for | ambience, fires, weather, thousands of particles, artists with the editor | hundreds of short game effects made as data by script |
| Looks | in the editor | in a test mode of the game |
| Change | asset, compile, save | text file, restart of the game |
| Combining | awkward: many assets with small differences | a line |
| Knows on the processor what is where | no, if simulated on the graphics card | yes, so the crowd rule is easy (`readability.md`) |
| Effort | none | a renderer, a parser, pools and test modes, all in C++; think twice for a small game |

We used both: Niagara for levels, our own player for everything in a fight. For a project with fewer than about 40 effects, or with an artist who works in the editor, Niagara alone is the better choice: a few general systems with user parameters (colour, radius, duration, amount).

## 2 A player for effects as data

- An effect is a list of layers; kinds: sprite, mesh, solid piece, decal, light, ribbon, beam, blade, another effect, shake. Curves are stored as 17 samples; short things in a long layer need finer ones at the start.
- One `UPrimitiveComponent` with a scene proxy draws all sprites and ribbons in one or two draw calls (one behind, one in front). Frames go to the render thread through a ring of buffers; nothing is allocated once the arrays have grown.
- Meshes, decals and lights come from pools filled at level start. Values for the material go through *custom primitive data*, not through dynamic material instances.
- Time: effects follow the hit stop of the fight, warnings and projectiles follow real time, or a stop makes the warning lie.
- In editor builds read the text file directly; for the packaged game store the same text in a data asset. **Do not forget to refresh it before cooking.** Let a test compare the two.

## 3 Niagara systems by script

Unreal 5.9 has toolsets for agents (plugin `AllToolsets`; in Python `unreal.ToolsetRegistry.execute_tool(toolset, tool, json)`). `NiagaraToolsets.NiagaraToolset_System` can create systems, add emitters and modules, set inputs and renderers. What worked:

- Every emitter from the template *Minimal*, plus a spawn rate, plus two or three "Set Parameters" modules whose inputs are HLSL expressions.
- **A particle's path as a closed formula of its age**: position = start + f(age, random numbers), size, colour and alpha as formulas of the normalised age. No forces, no solver, the same at every frame rate, trivial to write as text. Store four random numbers at birth in own attributes.
- Three user parameters for all: colour, half size of the box, scale. Spawn rate = area x density, with a lower and an upper limit.
- Positions relative to the owner; watch for local and world space.
- Refill existing systems in place. Deleting one while levels point at it crashed our editor.
- Give all of them an effect type that pauses what the camera does not see, and enough warm-up time that smoke does not begin when the level opens.

### The trap that cost us most: parts of systems vanish without a word

*Symptom:* an emitter is missing in the game although it stands in the asset, or smoke stands in the origin of the world. Nothing in the log. Every later load and every cook has the same fault.
*Cause:* each edit starts a compile in the background and does not wait. An edit during a running compile can get the older result under its own key, and the wrong result goes into the derived data cache.
*Cure:* wait for the compiler after **each** edit; compile the finished system once more by force; check; save only then. Python has no call for it, so a small editor function in C++ does it:

```cpp
// editor module, needs Niagara and NiagaraEditor
FString UMyFxTools::CheckNiagara(UNiagaraSystem* System, bool bForce)
{
	if (!System) { return TEXT("no system"); }
	if (bForce) { System->RequestCompile(true); }
	System->WaitForCompilationComplete(false, false);
	FString Out;
	const UNiagaraScript* First = System->GetSystemSpawnScript(); const UNiagaraScript* Update = System->GetSystemUpdateScript();
	if (!First || !Update) { return TEXT("no system scripts"); }
	// these two carry the state and the spawn rate of every emitter; one that is not in there never starts
	if (First->GetVMExecutableData().Attributes != Update->GetVMExecutableData().Attributes) { Out += TEXT("spawn and update script disagree\n"); }
	for (const FNiagaraEmitterHandle& H : System->GetEmitterHandles())
	{
		const FName State(H.GetUniqueInstanceName() + TEXT(".ExecutionState"));
		bool bFound = false;
		for (const auto& V : Update->GetVMExecutableData().Attributes) { bFound |= V.GetName() == State; }
		if (H.GetIsEnabled() && !bFound) { Out += H.GetName().ToString() + TEXT(" is missing in the compiled system\n"); }
	}
	return Out;   // also look at GetLastCompileStatus() and HasByteCode() of every script
}
```

(Shortened from ours; compile it before you trust it.) Then check twice more: in a **fresh process** that only loads (that is what a cook gets), and in the running game, where each emitter that should spawn must have particles and they must stand near their system.

## 4 Materials by script

- `unreal.MaterialEditingLibrary` with one *Custom* node that holds the HLSL is far easier to write and compare than fifty nodes.
- Unlit, two-sided, blend mode *AlphaComposite* for all sprites (premultiplied, see `textures-and-meshes.md`), fog per pixel off.
- Materials compile only in a process **with a renderer**; with `-nullrhi` the script runs through and nothing useful is stored. Everything else (textures, meshes, Niagara, data) works without one.
- Set "used with instanced static meshes" (and the like) in the script. The editor may add it silently, the packaged game cannot.
- Texture arrays (`UTexture2DArray`) keep all sheets in one draw call. Import as linear, mask or uncompressed.

## 5 Decals

- They fall on characters and weapons unless `SetReceivesDecals(false)` is set there. Every newly spawned part needs it again, attachments too.
- Sort order: warnings on top, then fields, then stains.
- A decal that was never drawn has no shader yet: our first blood of a session was a green grid. See 7.
- On stairs and slopes give the box enough depth, and fade by the angle of the surface.

## 6 Brightness

Emissive values are multiplied by the exposure of the level. The node *EyeAdaptationInverse* on the emissive output makes 1.0 the same everywhere before tone mapping, so effects can be tuned once. Bloom then depends on values above about 1; keep bodies below and only cores above.
Light pulses in candelas, short, without shadows. Two or three at once are plenty.

## 7 First use and hitches

- Draw every mesh and every decal of the pools for a few frames while loading, tiny and in front of the camera. Then no shader is built in the first fight.
- Own components should collect their pipeline states early (`CollectPSOPrecacheData`).
- Nothing in a hit may load an asset, create a component or a dynamic material.

## 8 Files, cooking, running games

- An uncooked running game keeps the assets it loaded open, and saving fails with "Error moving file". Close the game, or let it release its packages on a signal, and repeat the save until it succeeds. Check the time stamp of the file; the script may still say "done".
- Every asset that is only named in data (not referenced by a class) must be listed for cooking, or it is missing in the package only.
- Test the package, not only the editor build.

## 9 Test modes worth their time

Command-line switches of the game itself, each a few dozen lines:

| Switch | Does |
|---|---|
| gallery, with a list of names, a level as stage, a tag | plays each effect through the real calls, fixed time step, saves pictures |
| check, works with `-nullrhi` | runs every effect and fails if a layer never draws anything |
| systems | every Niagara system: does each emitter have particles, and are they near their system? |
| performance | the thickest fight, effects drawn and hidden in turns each second, medians of both |
| judge | the ruler of `readability.md` in a fight that always runs the same |
| other data file | the same fight with yesterday's effects |

## 10 Traps

The last three are known from elsewhere; we built against them and did not meet them ourselves.

| Symptom | Cause | Cure |
|---|---|---|
| Effects differ between two "equal" test fights | the time step or the start of the match differs a little | pair pictures by *event* (same blast), not by second |
| Trail cuts straight through the arc | one sample per frame at 30 fps | sample the animation in between, or lay a curve through the samples |
| Sprites pop in front of each other | sorted by the centre of the component | sort within your own buffer by depth plus an offset per layer |
| A number in the effect data has no effect at all | the parser takes a number there and got a curve, or the name is misspelt | let the parser complain about unknown names and wrong kinds. Ours was silent |
| Additive effect vanishes in fog | fog is applied to it as well | fog off in the material, or a covering part |
| Mesh effect disappears at the edge of the screen | bounds of the resting mesh, but the shader moves it | larger bounds |
| Hit effects in a packaged game are yesterday's | the data asset was not refreshed before the cook | a test that compares file and asset |
