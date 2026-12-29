# In Unreal (seen in 5.9, Windows)

Contents: 1 Slate or UMG · 2 What to build once · 3 Drawing pieces · 4 Text and fonts · 5 Textures · 6 Interface materials · 7 Layers, input, focus ·
8 Things over heads · 9 Mouse pointers · 10 Demo mode and pictures · 11 Import without the editor window · 12 Traps

Code to start from: `scripts/unreal_ui_kit.h` (painter, material brush, layer, waiting, screenshot; compiles in 5.9, trimmed from a finished interface) and `scripts/unreal_import_ui.py`.

## 1 Slate or UMG

We wrote everything in C++ with Slate: each screen is a function that returns widgets, each special part a leaf widget with one `OnPaint`. It suited work by script: text files, no assets that somebody else has open, one place for style, changes seen after one build. The price: no preview in an editor, and a compile for each move of ten units (reading the positions from console variables while trying things out would save some of them; we did not do it).

UMG was never tried here. It has clear advantages when a person arranges screens by mouse. Both can be mixed: a Slate leaf inside a UMG widget, or the reverse. Everything below about corners, textures, fonts and materials is the same in both, because UMG draws through Slate.

## 2 What to build once

- `Style`: colours, brushes by name with a table (*texture, size in design units, margins*), fonts by role, `Num()`, `Fit()`.
- `Painter`: a small struct made in `OnPaint` that holds geometry, element list, layer and tint, with `Box`, `Text`, `Frame`, `Shadow`, `KeyCap`. It turns a screen part into ten readable lines.
- `Layer`: opens and closes a part from a condition (`On_Lambda`), builds the content when it opens, drops it after closing, moves it, takes the clicks away while it closes.
- `Overlay`: one leaf widget across the screen for everything that hangs over heads.
- `Root`: owns all layers in drawing order; a subsystem of the game instance adds it to the viewport.

**Scale.** `UUserInterfaceSettings`: scale rule *scale to fit*, design size 1920 x 1080. That is "the smaller side decides" for the whole interface; `FGeometry::Scale` tells you the present factor when you need one real pixel.

## 3 Drawing pieces

**Nine-slice corners come out in the wrong size.** `ESlateBrushDrawType::Box` takes the margins as a share of the *texture's pixels* and draws the corners that large, whatever `ImageSize` says. A frame painted at double size gets double corners. Cure: hand Slate a box measured in texture pixels and scale that box as a whole (`FPainter::Box` in the kit). In UMG the same should happen, since it draws through Slate; there a scale box round the piece or a texture at exact size would be the way (not tried).

**A big frame whose edges must repeat** is drawn as eight brushes with UV regions on one texture (`SetUVRegion`): four corners, and each edge as *n* whole repeats, where n = round(length / piece).

**Slate stands on an editor stand-in.** In an uncooked run a texture is a 32 x 32 placeholder until its build is done, and a brush made in that moment keeps the wrong corner size. `FTextureCompilingManager::Get().FinishCompilation(...)` before making the brush (editor builds only).

**Layers.** Things in one layer id may be drawn in any order (they are batched by texture). Give text a higher id than its plate; return the highest id used, or the next widget draws below you.

**Brushes are kept by pointer.** A brush on the stack or in a growing array crashes a frame later. Keep them in stable storage and empty it before the engine shuts down.

**Moving with a render transform** (`SetRenderTransform`) costs no new layout; changing padding does.

## 4 Text and fonts

- `FSlateFontInfo::Size` is in points at 96 dpi: size = design units x 0.75.
- Build an `FStandaloneCompositeFont` from imported font faces and pick the weight by name. Font face: loading *inline*, hinting *none*; with hinting the letters jump while a text moves or scales.
- Outlines: `OutlineSettings.OutlineSize = 1` for 24-unit text, 2 to 3 for the big ones. Its colour does **not** follow the letters' opacity in a way that looks right: multiply its alpha by the square of the letters' opacity.
- Measure with `GetFontMeasureService()->Measure(text, font, 1.f)` in design units. To fit: measure once at full size and set the size by the ratio, not below 60 %.
- Text in a scaled element (numbers that jump out) still looked sharp at 1.55 times; for more, ask for the larger font size.

## 5 Textures

Group *UI*, never stream, BC7, sRGB on (off for noise), trilinear, mips by simple average, clamp (wrap for tiling grounds and noise), sides a power of two or there are no mips. Uncompressed (`EditorIcon`) for small frames, gradients, pointers. Without "never stream", the first opening of a screen shows blurred icons.

## 6 Interface materials

Things that move belong into materials: liquid in a health bar, clock wipe over an ability, smoke behind text, glow round a selected button, portrait in a circle with grey for the fallen, a card that burns away, a glint over the main button. Seven such materials carried the whole interface.

- Domain *User Interface*. Emissive is the colour, opacity the alpha. `VertexColor` is the tint of the widget: multiply with it, or fading does nothing.
- **One Custom node per material** with all logic as HLSL, parameters as its inputs, output float4. Then the material is a text file that can be read, compared and built by script (`*.hlsl` in the import script).
- `fwidth()` gives edges that are one pixel soft at every size: `saturate(distance / fwidth(distance) + 0.5)`.
- Give width/height as a parameter, or circles become eggs.
- Set parameters only when they changed. Create one dynamic instance per widget that needs its own values.
- Burning away a whole panel: `SRetainerWidget` with an effect material that reads `Texture`, blend mode *AlphaComposite* (its picture has premultiplied alpha). It renders the panel into a texture each frame, so use it only while it burns.
- Materials need a renderer to be compiled in a command line run: `-AllowCommandletRendering`, no `-nullrhi`. `recompile_material` returns before the work is done; `get_statistics` waits and raises with file and line if the HLSL has a mistake.

## 7 Layers, input, focus

- **Visibility decides who gets the mouse.** Titles, subtitles, effects, closing layers: `HitTestInvisible`. Containers with buttons in them: `SelfHitTestInvisible`. A plain `Visible` box over the whole screen swallows every click for the game.
- In slots with `HAlign_Center` a one-sided padding moves the thing by the *whole* padding (position = middle + left - right), not by half as on a web page. Centred things with one-sided padding stand twice as far off as planned.
- Pad and keys for the whole interface: an `IInputProcessor` (`RegisterInputPreProcessor`). It sees keys before the game does; return true for what was used.
- After loading a level the viewport takes the keyboard focus back. Set it again (`FSlateApplication::SetKeyboardFocus`, or the input mode of the player controller) once the level is up.
- Keep the button alive during its own click: the action may rebuild the screen and destroy it (`const TSharedRef<SWidget> Keep = AsShared();`).
- Widgets that were not painted have no valid geometry. Read positions after the first painted frame (`GetTickSpaceGeometry`, `GetPaintSpaceGeometry` when a render transform is on it).

## 8 Things over heads

One `SLeafWidget` over the whole screen. Take the projection once per paint (`ULocalPlayer::GetProjectionData` -> `ComputeViewProjectionMatrix`), then `FSceneView::ProjectWorldToScreen` per figure. Scale from the constrained view rectangle to the geometry, not from the window size: they differ with black bars. About 80 bars and their numbers stayed under 0.1 ms on a desktop processor. We never measured the usual way, a widget component per enemy; it is known to be much dearer.

Its data must come from the *drawn* positions of the figures (after smoothing), or bars shake against their owners.

## 9 Mouse pointers

`ICursor::CreateCursorFromRGBABuffer` + `SetTypeShape` give a real Windows pointer from your picture for each `EMouseCursor`. It needs the pixels on the processor, and a cooked texture no longer has them: compile the PNG into the program as a byte array, or ship it as a raw file. Make it again when the window size changes. Hot spot = share of the size (`scripts/cursor_tip.py`). The platform code swaps red and blue itself; if the pointer is blue instead of gold, you did it too.

## 10 Demo mode and pictures

- Switches come from `FParse::Value(FCommandLine::Get(), ...)`; commas in a value need the variant that does not stop at separators (`bShouldStopOnSeparator = false`).
- Before a picture: `FAssetCompilingManager::Get().GetNumRemainingAssets()`, `GShaderCompilingManager->GetNumRemainingJobs()`, `IsAsyncLoading()` all zero, then a few frames (`UiKit::StillLoading`).
- `FScreenshotRequest::RequestScreenshot(file, true, false)`: *true* puts the interface on it. Take the pixels from `UGameViewportClient::OnScreenshotCaptured()`, set alpha to 255 and write the PNG on another thread. Wait for that thread before you quit.
- A game without a window: `-RenderOffscreen`. With `-nullrhi` Slate neither draws nor ticks widgets: a button test finds none. Forcing it to (`Slate.SkipWidgetDrawingInHeadlessMode 0`) ended in an assertion in the viewport for us.
- Pointer for hover states: `FSlateApplication::ProcessMouseMoveEvent` with a made-up `FPointerEvent`. Keys and sticks: `ProcessKeyDownEvent`, `ProcessAnalogInputEvent`.
- `DisableAllScreenMessages`, or the engine's own warnings stand in your pictures.

## 11 Import without the editor window

`scripts/unreal_import_ui.py`, by command line. Pictures and fonts work with `-nullrhi`, materials do not. An asset that a running game has loaded cannot be saved on Windows; the script names the program that holds it. Import over the same name keeps all references.

## 12 Traps

| Seen | Cause | Cure |
|---|---|---|
| Rounded corners huge or tiny | margins count in texture pixels | section 3 |
| Works in the editor build, grey boxes in the first picture | stand-ins while things are built | wait for the counters in section 10 |
| Fades do nothing on material brushes | tint not multiplied in | `VertexColor` |
| Noise material fails to compile: "sampler type" | texture has sRGB off, node says colour | sampler type *linear colour*; both must agree |
| Half of a line of code is gone | a `//` comment in the middle of a long line | comments at the end of a line only, `/* */` inside |
| Clicks go through or stop at an invisible thing | visibility kind | section 7 |
| Menu is dead until one clicks once | focus lost at level load | section 7 |
| Thin vertical seam in a tiled ground | clamp instead of wrap, or a picture that does not tile | texture address, then the picture |
| Packaged game has no pointer picture | cooked textures have no pixels for the processor | section 9 |
