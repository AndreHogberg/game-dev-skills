"""The list of cues, and what every KIND of cue needs. Imported by recipe files and by build.py; not a program.

    from cues import cue, alias
    @cue('weapon.swing.sword', 'SwingSword', 5, 'swing', notes='Start 70 ms before the blade touches.')
    def _(i): return mix(L('whoosh_a', take=i, st=[-2, 0, 1, -1, 2][i]), L('steel_ring', g=-18, at=.04, hpf=2500))

id      what the game asks for: area.thing.moment
name    file name: SFX_<name>_01.wav ... one file per variation; i counts them from 0
kind    a row of KINDS: loudness, mono or stereo, how the ends are cut, and defaults for the engine
Keyword arguments change single values of the kind for this cue (target=-15, loop=True, radius_m=40, ...).

A project changes the table with a file kinds.json in its folder, e.g. {"hit": {"target": -17}, "engine": {"like": "power_loop", "target": -24}}
"""

import collections, json

CUES, ALIAS = collections.OrderedDict(), collections.OrderedDict()


def _k(
    target,
    mode='m',
    positional=True,
    radius_m=24,
    at_once=6,
    cooldown_ms=0,
    pitch=0.05,
    volume_db=1.5,
    lows=0.3,
    tail=-50,
    group='sfx',
    **more,
):
    return dict(
        target=target,
        mode=mode,
        positional=positional,
        radius_m=radius_m,
        at_once=at_once,
        cooldown_ms=cooldown_ms,
        pitch_random=pitch,
        volume_random_db=volume_db,
        lows=lows,
        tail=tail,
        group=group,
        **more,
    )


# target: LUFS. mode m = loudest 400 ms, i = integrated. lows = largest share of the energy allowed below 80 Hz. tail = where a decay counts as over (dB under the loudest moment)
# align='peak' puts the loudest moment at peak_ms (swings), align='hit' puts the first strong moment at 5 ms (impacts)
KINDS = dict(
    swing_light=_k(-27, radius_m=18, cooldown_ms=30, lows=0.2, align='peak', peak_ms=70),
    swing=_k(-25, radius_m=20, cooldown_ms=30, lows=0.25, align='peak', peak_ms=70),
    swing_heavy=_k(-23, radius_m=22, at_once=5, cooldown_ms=30, lows=0.35, align='peak', peak_ms=70),
    hit=_k(-19, at_once=8, cooldown_ms=25, align='hit', most=9.5),
    hit_heavy=_k(-17, radius_m=28, at_once=4, cooldown_ms=40, lows=0.38, align='hit', most=9.5),
    hit_crit=_k(-15.5, radius_m=32, at_once=3, cooldown_ms=60, pitch=0.03, lows=0.4, align='hit', most=9.5),
    shot=_k(-22, at_once=8, cooldown_ms=25, most=9.5),
    step_light=_k(-34, radius_m=14, at_once=10, volume_db=2.5, lows=0.12, tail=-46),
    step_heavy=_k(-31, radius_m=17, at_once=10, volume_db=2.5, lows=0.2, tail=-46),
    cloth=_k(-29, radius_m=15, cooldown_ms=40, volume_db=2, lows=0.2),
    fall=_k(-22, at_once=5, cooldown_ms=40),
    cast=_k(-19, radius_m=32, pitch=0.03, volume_db=1, lows=0.4),
    impact=_k(-16, radius_m=36, pitch=0.03, volume_db=1, lows=0.4),
    blast=_k(-13.5, radius_m=45, at_once=4, pitch=0.02, volume_db=0.5, lows=0.45, align='hit'),
    power_loop=_k(-23, 'i', radius_m=28, at_once=4, pitch=0, volume_db=0, loop=True),
    effort=_k(-23, cooldown_ms=250, pitch=0.02, volume_db=1, lows=0.2, group='voice'),
    pain=_k(-21, cooldown_ms=300, pitch=0.02, volume_db=1, lows=0.2, group='voice'),
    death=_k(-19, radius_m=36, at_once=4, pitch=0.01, volume_db=0.5, lows=0.2, tail=-48, group='voice'),
    creature=_k(-21, radius_m=26, cooldown_ms=60, pitch=0.06),
    creature_big=_k(-18, radius_m=34, at_once=4, cooldown_ms=80, pitch=0.04, volume_db=1, lows=0.4),
    boss=_k(-15, radius_m=60, at_once=3, pitch=0.02, volume_db=0.5, lows=0.45),
    # the next five come from the trial with a cheerful racing game and from general practice; nobody has listened to them yet
    engine=_k(-25, 'i', radius_m=60, at_once=8, pitch=0, volume_db=0, lows=0.1, loop=True),
    boost=_k(-18, radius_m=50, at_once=3, pitch=0.03, volume_db=1, lows=0.2, align='hit'),
    bump=_k(-19, radius_m=40, at_once=4, cooldown_ms=80, lows=0.2, align='hit'),
    bounce=_k(-22, radius_m=30, cooldown_ms=60, pitch=0.03, lows=0.15, align='hit'),
    pickup=_k(-23, positional=False, radius_m=0, at_once=4, cooldown_ms=40, pitch=0, volume_db=1, lows=0.1, tail=-44, align='hit'),
    ui_tiny=_k(-35, positional=False, radius_m=0, at_once=2, cooldown_ms=30, pitch=0.03, volume_db=1, lows=0.2, tail=-46, group='ui'),
    ui=_k(-28, positional=False, radius_m=0, at_once=3, cooldown_ms=30, pitch=0.02, volume_db=0.5, lows=0.25, tail=-48, group='ui'),
    ui_big=_k(-20, positional=False, radius_m=0, at_once=2, pitch=0, volume_db=0, group='ui'),
    announce=_k(-17.5, positional=False, radius_m=0, at_once=2, pitch=0, volume_db=0, lows=0.4, tail=-46, group='ui'),
    stinger=_k(-17, positional=False, radius_m=0, at_once=1, pitch=0, volume_db=0, lows=0.4, group='music'),
    music=_k(-21, 'i', positional=False, radius_m=0, at_once=1, pitch=0, volume_db=0, loop=True, group='music'),
    bed=_k(-32, 'i', positional=False, radius_m=0, at_once=1, pitch=0, volume_db=0, loop=True, group='ambience'),
    spot_loop=_k(-30, 'i', radius_m=14, at_once=6, pitch=0.02, volume_db=0, loop=True, group='ambience'),
    far=_k(-30, positional=False, radius_m=0, at_once=2, pitch=0.04, volume_db=2, lows=0.4, tail=-42, group='ambience'),
)


def load_kinds(path):
    if path.exists():
        for k, v in json.loads(path.read_text('utf8')).items():
            base = v.pop('like', k)
            KINDS[k] = dict(KINDS.get(base) or _k(-20), **v)


def cue(id, name, n=1, kind='hit', trim=True, **changes):
    """trim=False keeps the start and the end as the recipe made them (for sounds with a deliberate lead-in)."""
    if kind not in KINDS:
        raise ValueError(f'{id}: no kind "{kind}". There are: {", ".join(KINDS)}')

    def deco(fn):
        if id in CUES:
            raise ValueError(f'cue {id} exists twice')
        CUES[id] = dict(id=id, name=name, n=n, kind=kind, trim=trim, fn=fn, meta=dict(KINDS[kind], **changes))
        return fn

    return deco


def alias(id, of):
    """Another name for an existing cue: same files, so the game can already ask for the finer distinction."""
    ALIAS[id] = of
