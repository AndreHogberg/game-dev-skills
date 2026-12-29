# In Unreal

Seen in 5.9 with C++. Other versions may differ.

Contents: 1 Offsets and tilt · 2 Stop · 3 Flash and other changes of the material · 4 Camera · 5 See-through things · 6 Ragdolls · 7 Bench and dials

## 1 Offsets and tilt

Put push and tilt on the *mesh component* or into the root of the pose (animation instance), never on the actor. The actor stays where the rules say. Tilt as a rotation round the ground point in the pose, before foot placement.
Whatever hangs on the actor (health bar, name, numbers) does not move along then. Give the interface a function that returns the *shown* place above the head.

## 2 Stop

- Single figure: multiply the time step that you hand to its animation and offsets (or `CustomTimeDilation` of the actor), and let it catch up afterwards.
- `SetGlobalTimeDilation` also slows timers, physics and particles, and on a listen server everything that runs on world time, for all players. If the rules run on a clock of their own it can be used for the local picture; otherwise keep away from it.
- Particle systems of the contact can follow with `CustomTimeDilation`; warnings must not.

## 3 Flash and other changes of the material

- Flash in two parts: raise the brightness parameter of the base colour (x 1.5 to 2 for two or three frames), and on top a scalar with a colour that mixes the base towards it and adds a little emission. The first keeps folds and dark parts, the second is needed in the dark and for a coloured flash (poison, fire). The second alone makes grey ghosts.
- Multiply the emission with `EyeAdaptationInverse`, otherwise the same number is weak in one level and burns out in the next. The picture still decides.
- Set it on dynamic material instances, and only when the value changes. Remember weapons and hair, they have materials of their own.
- Brightness, saturation and a tint as parameters pay for themselves: dull bodies, small differences within a pack and the repair of a monster that is too light all need no new texture. Keep the value the artist set for each material and multiply *that*, or the first change wipes out the artist's work.
- **A deferred decal that only has emission can only add light.** Opacity does not darken anything then. A dark edge, a shadow or "darker ground around the ring" needs a base colour (black is enough) in the same material. We had described a darker ground as working that had never been on the screen; an enlarged picture showed it.
- `fwidth` in a decal explodes at outlines and in dither holes. Clamp a line width derived from it on both sides, or the line fills whole patches.
- Figures from a pool: everything set this way has to be put back when the figure is used again.

## 4 Camera

- `UCameraComponent::FieldOfView` is horizontal. For a constant vertical angle: `hfov = 2 * atan(tan(vfov / 2) * aspect)`, with the size of the viewport, each frame.
- One actor that ticks *after* the figures and sets the camera. Otherwise it is one frame late and everything trembles while running.
- Temporal smoothing hides very thin lines and smears one-frame flashes. Judge with the setting that players will have.
- A near plane for a special moment: a camera component of your own that overrides `GetCameraView` and sets `PerspectiveNearClipPlane` of the view info.

## 5 See-through things

Masked material with a dither pattern whose threshold depends on the distance to the line from camera to figure (both from a material parameter collection). `ShadowReplace` with a constant 1 keeps the shadow whole. With temporal smoothing the pattern becomes a soft fade.
Every material of the object needs it, translucent and emissive parts included.

## 6 Ragdolls

- When all bodies simulate, the animation graph may not be evaluated any more. Anything of yours that lives in it (cloth on springs, foot placement) has to be fed from outside or gets switched off. Write one line into the log to see whether it runs.
- Give the bodies the velocity of the push, in the direction of the blow, at the pelvis and the chest and not at the root.
- Limit how many simulate; freeze them as soon as they sleep.

## 7 Bench and dials

- `-UseFixedTimeStep -FPS=60` for frame-exact pictures, `DisableAllScreenMessages` before them.
- `TAutoConsoleVariable<float>` for every dial; `GetValueOnGameThread()` where it is used. They can be set at the start with `-ExecCmds="My.Push 1.3"`.
- Without a renderer (`-nullrhi`) the viewport has no size, and keys and buttons do not arrive. Test input with a picture.
- The first use of an effect or material builds shaders. Film a second round, not the first blow after the start.
