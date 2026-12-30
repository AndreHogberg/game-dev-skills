# In Unreal

Seen in Unreal 5.9 with C++ on Windows. Everything here was built in code with plain sound waves; MetaSounds, Sound Cues, Quartz and the Audio Modulation plugin were not used, so this says nothing about them.

## The shape that worked

- A **game instance subsystem** owns the pool of audio components, the queue of lines and the buses; the rest of the game only says `Play(cue, where)` and `event happened`. It survives level changes; the components do not, so build the pool
  again when the world changes.
- **One submix per bus**, all children of one master submix. On the wave: `bEnableBaseSubmix = false`, `bEnableSubmixSends = true`, and the component sends to its bus with `SetSubmixSend(Bus, 1)`. Leave the base submix on and every sound
  arrives twice.
- **Gain, ducking, low-pass, meter and limiter in one small `FSoundEffectSubmix` of our own** on each bus. Ducking is then a number per bus and frame, and the meter comes for free, which is what makes the recording of levels per second
  possible. Sound mixes would do the ducking as well, but do not measure.
- We call `RegisterSoundSubmix(Submix, true)` on the audio device for every bus at the start, and set `bAutoDisable = false`, because the buses only carry sends and no asset in the level mentions them. Whether both are needed we did not try.
- Data in one data asset: cue → waves, bus, level, radius, most at once, cooldown. Nothing reads JSON at run time.

## Limits that surprise

| | |
|---|---|
| Only 32 sounds | `AudioMaxChannels` under the platform's target settings in `DefaultEngine.ini` (Windows: `[/Script/WindowsTargetPlatform.WindowsTargetSettings]`), **and** the audio quality level has its own number. We set 64, set `au.SetAudioChannelCount` as well, and log `GetMaxChannels()` at the start. The ini alone did not do it, and only the log told us. |
| 44.1 kHz | `AudioSampleRate=48000` in the same place |
| Silent or quiet recording in the background | the engine mutes a window without focus: `au.DisableAppVolume 1` and `FApp::SetUnfocusedVolumeMultiplier(1)`; on the submixes `bMuteWhenBackgrounded = false` |
| Sound off in automatic runs | test scripts often start with `-nosound`; a build made to run without sound says nothing about sound |
| Mono too soft against stereo | `[/Script/Engine.AudioSettings]`: `PanningMethod=EqualPower`, `MonoChannelUpmixMethod=EqualPower`; both are linear by default. And on the attenuation `NonSpatializedRadiusMode = Direct2D`: the default, omnidirectional, gives a near sound 1/n of its level on each of n channels, so it depends on the player's device. A placed stereo file gets 3 dB louder with equal power; lower it |
| A generated sound comes twice | `USoundWaveProcedural` goes to the base submix as well as to your own; `bEnableBaseSubmix = false` |
| 6 or 8 channels in the recording | the main submix has the layout of the Windows sound device; `check_mix.py` folds it to stereo |

## Importing by script

- `unreal.AssetImportTask` with a `SoundFactory` (`auto_create_cue = False`), `replace_existing_settings = False`, in batches of 40 with `collect_garbage()` between them.
- Fold everything that stands somewhere to one channel **before** importing. Stereo waves are not placed the same way.
- Store size and time of the source file as a metadata tag on the asset, and import only what changed. With 1260 files that decides whether one does it after every correction.
- Compression Bink; quality 65 for speech, 55 for effects, 70 for music. Lines were still understood in recordings of the finished game; nobody compared the qualities by ear.
- `LoadingBehavior = ForceInline` for speech and short effects: the start is there at once.
- **Saving fails while a running game holds the packages** ("could not be saved"). Look at the exit code of the importer and run it again; do not ship what it left.
- After importing, compare the count: lines in the script, files, assets, rows in the table. Four numbers, all the same.

## Loading

`RequestAsyncLoad` through the streamable manager, announcer first, then `AudioDevice->Precache(Wave, true, false)` a few per frame (we allowed 0.6 ms). A wave whose soft pointer already resolves can still be loading: check `RF_NeedLoad`,
`RF_NeedPostLoad` and the internal flag `AsyncLoading` before playing it. Keep a hard reference to what is loaded, otherwise the garbage collector takes it between two matches.

## Playing

- Pool components with `bAutoDestroy = false`, `SetAutoActivate(false)`. Before reuse: `Stop()`, sound, volume, pitch, attenuation, sends, filter, all of them, because the last user has left theirs.
- `bOverridePriority` and `Priority` on the component from the same score that decides about stealing, so that the engine and you agree on who goes.
- Virtualisation off for one-shots; for something generated that must keep its place in time (music) `PlayWhenSilent`.
- Listener: `PlayerController->SetAudioListenerOverride(nullptr, Point, Rotation)` every frame, with the point the camera looks at.
- Attenuation in code works: `NaturalSound`, −42 dB at the edge, inner radius 15 %, low-pass from 35 % of the radius. `NonSpatializedRadius` 15 m → 1.8 m keeps sounds near the listener in the middle.
- Time dilation: we set the pitch ourselves for the sounds of the world and leave speech and interface alone. Correct the time at which a voice becomes free as well.
- When a voice is free again we reckon ourselves (duration / pitch + 0.08 s) instead of waiting for a delegate; that also survives a level change.

## Recording the mix

```
Device->SetSubmixOutputVolume(&Device->GetMainSubmixObject(), 0.f);     // the loudspeakers stay silent, the recording does not
Device->StartRecording(&Device->GetMainSubmixObject(), Seconds);
...
Device->StopRecording(&Device->GetMainSubmixObject(), Channels, Rate);  // float samples
```

Save as 32-bit float: a level above full scale stays visible. Put it behind a switch on the command line together with the levels per second and the counts per cue (asked, played, held back by the cooldown, no voice free, too far, not
loaded). The columns "asked" and "played" side by side explain most complaints without listening.

## Console commands worth an hour

`Cue <part of a name>` plays every matching sound one after the other; `Say <speaker> <cue>` any line; `SayAll <speaker>` all of them; `Hear <folder>` plays wav files from the disk through the announcer's path with ducking, so that new voices can be heard in a real fight before anything is imported; a switch that runs lines without a file as silence of the right length, with subtitles, so that timing can be built before anything is recorded.

## Building

Dense lines with a `//` comment in the middle: everything behind it is gone, and it compiles. With us that removed the code that lets sounds follow their figures and that ends loops. Comments on their own line, and after every change to the audio code
one short recording with a look at the number of running voices.
