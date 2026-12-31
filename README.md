# Game development skills

Skills for coding agents such as Claude Code, written down after making a whole game with them: what worked, in which
order, with the numbers and the reasons, and the mistakes that cost time. They are meant for any game and any style.
Things that only hold for one engine or version say so.

## Install

```
npx skills add AndreHogberg/game-dev-skills --list                     # see what is here
npx skills add AndreHogberg/game-dev-skills -g -a claude-code          # choose, for all your projects
npx skills add AndreHogberg/game-dev-skills -s game-director -g -a claude-code -y
npx skills update -g                                                   # fetch newer versions later
```

Leave out `-g` to install into the current project only.

## Skills

| Skill | What it covers |
|---|---|
| [`game-director`](skills/game-director/SKILL.md) | Leading a whole game: deciding the look, order of work, many agents, review rounds, hand-over |
| [`game-concept-art`](skills/game-concept-art/SKILL.md) | Pictures one can model from: turnarounds, close-ups, style sheets, icons |
| [`game-blender-characters`](skills/game-blender-characters/SKILL.md) | Characters and creatures sculpted in Blender by script |
| [`game-blender-props`](skills/game-blender-props/SKILL.md) | Props, weapons, modular buildings and plants in Blender |
| [`game-rigging-animation`](skills/game-rigging-animation/SKILL.md) | Skeletons, weights, cloth, clips, retargeting, import |
| [`game-vfx`](skills/game-vfx/SKILL.md) | Effects: shapes, timing, layers, readability, cost |
| [`game-sound-design`](skills/game-sound-design/SKILL.md) | Effects, ambience and music from real recordings |
| [`game-voice-lines`](skills/game-voice-lines/SKILL.md) | Announcer and character voices, from casting to the mix |
| [`game-levels-lighting`](skills/game-levels-lighting/SKILL.md) | Zones, ground, set dressing and light |
| [`game-ui`](skills/game-ui/SKILL.md) | Screens, HUD, icons, frames, fonts, sizes |
| [`game-combat-feel`](skills/game-combat-feel/SKILL.md) | Camera, hits, telegraphs, deaths, feedback |
| [`unreal-game-engineering`](skills/unreal-game-engineering/SKILL.md) | Rules, tests, bots, network, builds, packaging and speed in Unreal |

Each folder has a `SKILL.md`, and where needed `references/` (depth), `scripts/` (tools, mostly Python) and
`evals/cases.md` (orders to try the skill on).

## Licence

MIT, see [LICENSE](LICENSE).
