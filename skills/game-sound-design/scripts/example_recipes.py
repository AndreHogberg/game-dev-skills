"""How a recipe file looks. Copy it to <project>/recipes/, put your own recordings into raw/ and change the names.
selftest.py builds exactly these with stand-in recordings, so this file is known to run.

A recipe decides which recordings, which part, pitch and balance. It never sets the final level: build.py does, from the kind of the cue.
i is the number of the variation, from 0. Change the take first; pitch, timing and balance only on top of that.
"""

from soundkit import *
from cues import cue, alias


@cue('tool.swing', 'ToolSwing', 4, 'swing', notes='Loudest 70 ms after the start: play it 70 ms before the contact.')
def _(i):  # air first, a second colour later and quieter, the material of the tool only as a glint on top
    return mix(
        L('whoosh', take=i, tr=(2, 0)),
        L('whoosh', take=i + 2, st=-3, g=-5, at=0.03, lpf=2500),
        L('metal_ring', take=i, st=i - 1, g=-20, at=0.05, hpf=2500, b=0.4),
    )


@cue('tool.hit.wood', 'ToolHitWood', 4, 'hit')
def _(i):  # attack (short and hard) + body (low, what gives weight) + sweetener (what it is made of), a little recorded room last
    x = mix(
        L('wood_knock', take=i, tr=(4, -3)),
        L('thud', take=i, st=[0, -1, 1, -2][i], g=-5, lpf=500),
        L('debris', take=i + 1, g=-14, at=0.02, hpf=900),
    )
    return room(x, 'room_clap', -21, 0.22)


alias('tool.hit.fence', 'tool.hit.wood')


@cue(
    'world.blast', 'Blast', 3, 'blast', align=None, notes='The crack comes 60 ms after the start.'
)  # align=None: otherwise the lead-in is cut away as silence before the hit
def _(i):  # 60 ms of air sucked in, a crack, a pressed body that stays under the crack, debris that tells the size
    return mix(
        L('whoosh', take=i, rev=True, b=0.2, fo=0.005, g=-13),
        L('wood_knock', take=i, st=-4, at=0.06, tr=(6, -3)),
        L('metal_ring', take=i, st=-9, g=-7, at=0.062, lpf=5000, b=0.25),
        L('thud', take=i, st=-7, g=-6, at=0.065, drive=8, cp=(-20, 4, 3, 90)),
        L('debris', take=i, st=-4, g=-15, at=0.12),
    )


@cue('step.gravel', 'StepGravel', 5, 'step_light')
def _(i):
    return mix(L('debris', take=i, hpf=250, b=0.18), L('thud', take=i, st=5, g=-9, lpf=900, b=0.12))


@cue('ui.confirm', 'UiConfirm', 1, 'ui', tonal_ok=True)
def _(i):
    return mix(L('wood_knock', take=2, st=7, tr=(3, -6)), L('metal_ring', take=1, st=5, g=-12, at=0.03, hpf=1500, b=0.3))


@cue('world.stream', 'StreamLoop', 1, 'spot_loop')
def _(i):  # a loop on a circle: the drops may ring over the end, they come out again at the start
    n = 8.0
    return loopmix(
        n, L(bed('wind', length=n, hpf=150), fo=0), *[L('debris', take=k, st=3, g=-14 - k % 3 * 3, at=0.4 + k * 1.27) for k in range(6)]
    )


@cue('race.engine', 'RaceEngine', 1, 'engine', notes='One loop per speed; pitch it by at most 4 semitones and cross-fade to the next.')
def _(i):  # something with a beat: cycle() joins it on the beat, bed() would double the strokes
    n = 3.0
    return loopmix(
        n, L(cycle('motor', length=n, st=3), fo=0, hpf=120, lpf=6000, tr=(2, 0)), L(bed('wind', length=n, st=5, hpf=800), fo=0, g=-14)
    )


@cue('item.pickup', 'ItemPickup', 4, 'pickup')
def _(i):  # the tin rattles without a pause, so single strikes are taken (hit=) and not takes
    return mix(L('tin', hit=i, tr=(-5, 0), hpf=350, lpf=8000, eqb=[('b', 3200, -3)]), L('wood_knock', take=i, st=9, g=-8, b=0.09, lpf=3500))


@cue('world.square', 'SquareAmbience', 1, 'bed')
def _(i):  # a wide bed although all clips are mono: left and right are different pieces of the same sort of place
    n = 20.0
    C = [('chatter_a', 0, None), ('chatter_b', 0, None)]
    return loopmix(
        n,
        L(scatter(C, n, 1, hpf=250, lpf=4000), fo=0, pan=-0.75),
        L(scatter(C, n, 2, hpf=250, lpf=4000), fo=0, pan=0.75),
        L(bed('wind', length=n, hpf=300), fo=0, g=-10),
    )
