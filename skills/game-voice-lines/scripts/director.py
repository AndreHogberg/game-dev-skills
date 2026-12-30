"""The rules of who may speak when, as a small model without an engine. Feed it what happens in a match and read what would be
said, what is lost, and how often each take is heard in an hour. Then port the class Director; it is meant to be read.

  python director.py lines.json rules.json hour.json --manifest voice/final/manifest.json --save events.csv
  python director.py lines.json rules.json events.csv --log said.csv

rules.json: { "voice_of_god": ["announcer"],          speakers with a mouth of their own; everybody else shares the second one
              "hearing": 17,                          metres; characters further away are not heard and therefore do not speak
              "rules": [ {"who": "announcer", "cue": "last_lap", "prio": 60, "chance": 1, "cooldown": 20, "delay": 0.4, "wait": 2},
                         {"who": "announcer", "cue": "danger", "prio": 95, "wait": 1.5, "urgent": true},
                         {"who": "*", "cue": "overtake", "prio": 30, "chance": 0.4, "cooldown": 12, "wait": 0.5, "others": 0.5} ] }
  prio 0-100; below 50 is chatter. delay = after the moment itself, so that the bang is heard first. wait = how long the line stays
  true once it is due. urgent = may cut short what the OTHER mouth is saying, if that is chatter or 25 points less important: orders, dangers, clocks.
  others = chance factor for characters who are not the player's own; without it only the own one says this. The first rule that fits counts.

What happened is either a table or the description of a match, from which a whole evening is drawn by lot:
events.csv: time,speaker,cue      in seconds, one row for every moment at which the game would ask for a line. Two more columns if you
                                  have them: mine (1 = the player's own character, or nobody's; 0 = somebody else's) and distance (metres)
hour.json:  { "minutes": 60, "round": 240, "characters": ["zib", "nova", "bolt"], "rounds_per_match": 3, "field": 60,
              "moments": [ {"who": "announcer", "cue": "last_lap", "at": 150},
                           {"who": "own", "cue": "overtake", "from": 10, "to": 200, "times": 6},
                           {"who": "others", "cue": "overtake", "from": 10, "to": 200, "times": 20},
                           {"who": "own", "cue": {"win": 1, "": 3}, "at": 201, "then": {"announcer": "winner"}} ] }
  Seconds count from the start of a round; "times" is the average per round. own and others are drawn anew for every match. A cue may be a
  choice with weights, "" is nothing. "then" is asked for at the same moment; "chance" leaves a moment out. Others stand anywhere in the field.
Needs numpy (through voicelib)."""
import argparse, collections, csv, json, random, sys
from fnmatch import fnmatch
from pathlib import Path
from voicelib import Line, file_name, plain, read_script

CHATTER = 50                    # below this a line is decoration
BETTER_BY = 25                  # so much more important must a line be to cut another one short
BREATH = (2.5, 1.5)             # seconds of silence, whoever spoke last, before chatter: first mouth, second mouth
GAP = 4.                        # seconds between two pieces of chatter from the shared mouth
IMPORTANT = 65                  # from here on a lost line is reported by name


class Mouth:
    def __init__(self): self.queue, self.now, self.end, self.quiet, self.chat = [], None, 0., -99., -99.


class Director:
    def __init__(self, script, rules, seconds, rng):
        self.lines = {(sp, cue): texts for sp, s in script["speakers"].items() for cue, texts in s["lines"].items()}
        self.rules, self.gods, self.seconds, self.rng = rules["rules"], set(rules.get("voice_of_god", ["announcer"])), seconds, rng
        self.mouths = (Mouth(), Mouth()); self.bags, self.last, self.said_at = {}, {}, {}
        self.hearing = rules.get("hearing", 1e9); self.lost, self.missed = collections.Counter(), collections.Counter(); self.log = []

    def ask(self, t, speaker, cue, mine=True, distance=0.):
        """Something has happened. The line gets a place in the queue or is dropped at once."""
        rule = next((r for r in self.rules if fnmatch(speaker, r["who"]) and fnmatch(cue, r["cue"])), None); key = (speaker, cue)
        if rule is None or key not in self.lines: self.lost[f"{speaker}.{cue}: no rule or no line"] += 1; return
        god = speaker in self.gods; chance = rule.get("chance", 1) * (1 if mine or god else rule.get("others", 0))
        if not chance: self.lost["somebody else's character, and the rule has no \"others\""] += 1; return
        if not god and distance > self.hearing: self.lost["too far away"] += 1; return
        if self.rng.random() > chance: self.lost["left out by chance"] += 1; return
        if t - self.said_at.get(key, -1e9) < rule.get("cooldown", 0): self.lost["cooldown"] += 1; return
        m = self.mouths[speaker not in self.gods]; due = t + rule.get("delay", 0)
        m.queue = [q for q in m.queue if q["key"] != key]                            # the newer news replaces the older
        m.queue.append(dict(key=key, prio=rule["prio"], due=due, until=due + rule.get("wait", 2), asked=t, urgent=rule.get("urgent", False)))
        if len(m.queue) > 6: q = min(m.queue, key=lambda q: q["prio"]); m.queue.remove(q); self.lose(q, "queue full")

    def lose(self, q, why):
        self.lost[why] += 1
        if q["prio"] >= IMPORTANT: self.missed[".".join(q["key"])] += 1

    def take(self, key):
        """A shuffled bag: no take comes again before all were heard, and never the same one twice running."""
        bag = self.bags.get(key)
        if not bag:
            bag = list(range(1, len(self.lines[key]) + 1)); self.rng.shuffle(bag)
            if len(bag) > 1 and bag[-1] == self.last.get(key): bag[0], bag[-1] = bag[-1], bag[0]
            self.bags[key] = bag
        self.last[key] = bag.pop(); return self.last[key]

    def stop(self, m, t):
        """Ends a line in the middle: fade in 0.1 s, and end the subtitle here as well."""
        self.log[-1]["cut"] = True; m.now, m.quiet = None, t

    def tick(self, t):
        for m in self.mouths:
            if m.now and t >= m.end: m.now, m.quiet = None, m.end
            for q in [q for q in m.queue if t > q["until"]]: m.queue.remove(q); self.lose(q, "came too late")
        silent = t - max(m.quiet for m in self.mouths)                               # since anybody spoke
        for i, m in enumerate(self.mouths):
            other = self.mouths[1 - i]; due = [q for q in m.queue if t >= q["due"]]
            if not due: continue
            best = max(due, key=lambda q: q["prio"]); waiting = [q["prio"] for q in other.queue if t >= q["due"]]
            if i == 1 and waiting and not (best["urgent"] and best["prio"] > max(waiting)): continue      # the announcer has the next word
            if other.now:                                                            # never two voices at once
                if not best["urgent"] or other.now["prio"] >= CHATTER and best["prio"] < other.now["prio"] + BETTER_BY: continue
                self.stop(other, t)
            elif m.now:
                if best["prio"] < m.now["prio"] + BETTER_BY: continue
                self.stop(m, t)
            elif best["prio"] < CHATTER and (silent < BREATH[i] or i and t - m.chat < GAP): continue
            m.queue.remove(best); n = self.take(best["key"]); m.now, m.end = best, t + self.seconds(best["key"], n) + .15; self.said_at[best["key"]] = t
            if best["prio"] < CHATTER: m.chat = m.end
            self.log.append(dict(time=t, key=best["key"], take=n, late=t - best["due"], prio=best["prio"], cut=False))


def evening(d, rng):
    """Rows (time, speaker, cue, mine, distance) for hour.json: rounds one after another, moments strewn over them by lot."""
    rows = []; people = d.get("characters", []); long = d["round"]; own = None
    for n in range(max(1, round(d.get("minutes", 60) * 60 / long))):
        if n % d.get("rounds_per_match", 1) == 0 and people: own = rng.choice(people)
        for m in d["moments"]:
            if m["who"] in ("own", "others") and not people: sys.exit(f"\"{m['who']}\" needs \"characters\"")
            if "at" in m: times = [m["at"]]
            else:
                times, t = [], m.get("from", 0)
                while m.get("times", 1) > 0:                                         # like buses without a timetable
                    t += rng.expovariate(m.get("times", 1) / (m.get("to", long) - m.get("from", 0)))
                    if t >= m.get("to", long): break
                    times.append(t)
            for t in times:
                if rng.random() > m.get("chance", 1): continue
                mine = m["who"] != "others"; who = own if m["who"] == "own" else m["who"] if mine else rng.choice([p for p in people if p != own] or people)
                cue = m["cue"] if isinstance(m["cue"], str) else rng.choices(list(m["cue"]), list(m["cue"].values()))[0]
                away = 0 if mine else d.get("field", 0) * rng.random() ** .5
                rows += [(round(n * long + t, 2), w, c, mine or w != who, away if w == who else 0.) for w, c in [(who, cue), *((own if w == "own" else w, c) for w, c in m.get("then", {}).items())] if c]
    return sorted(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("script"); p.add_argument("rules"); p.add_argument("events", help="events.csv or hour.json"); p.add_argument("--save", help="writes the events drawn from hour.json"); p.add_argument("--manifest", help="of make_lines.py, for the true lengths"); p.add_argument("--log", help="writes what was said, for sound_log.py")
    p.add_argument("--repeats", type=float, default=4); p.add_argument("--seed", type=int, default=1); p.add_argument("--quiet", action="store_true", help="only the summary"); a = p.parse_args()
    script = read_script(a.script); rules = json.loads(Path(a.rules).read_text(encoding="utf-8-sig")); man = json.loads(Path(a.manifest).read_text(encoding="utf8")) if a.manifest else {}
    text = lambda key, n: script["speakers"][key[0]]["lines"][key[1]][n - 1]
    def seconds(key, n):
        m = man.get(file_name(Line(*key, n, "")))
        return m["speech_seconds"] if m else 1.2 + .29 * len(plain(text(key, n)).split())
    try:
        if a.events.endswith(".json"): events = evening(json.loads(Path(a.events).read_text(encoding="utf-8-sig")), random.Random(a.seed))
        else:
            with open(a.events, encoding="utf-8-sig", newline="") as f:
                events = sorted((float(r["time"]), r["speaker"].strip(), r["cue"].strip(), (r.get("mine") or "1").strip() != "0", float(r.get("distance") or 0)) for r in csv.DictReader(f))
    except OSError as e: sys.exit(f"cannot read {a.events}: {e.strerror}")
    except (KeyError, ValueError) as e: sys.exit(f"{a.events}: every row needs time,speaker,cue, every moment who,cue and at or times ({e})")
    if not events: sys.exit(f"{a.events} is empty")
    if a.save:
        with open(a.save, "w", encoding="utf8", newline="") as f: w = csv.writer(f); w.writerow(["time", "speaker", "cue", "mine", "distance"]); w.writerows([t, sp, cue, int(mine), round(far, 1)] for t, sp, cue, mine, far in events)
    d = Director(script, rules, seconds, random.Random(a.seed)); i = 0; end = events[-1][0] + 15
    for step in range(int(events[0][0] * 20), int(end * 20)):                        # 20 times a second is enough for speech
        t = step / 20
        while i < len(events) and events[i][0] <= t: d.ask(*events[i]); i += 1
        d.tick(t)
    if not a.quiet:
        for l in d.log: print(f"{l['time']:8.2f} s  {'.'.join(l['key'])}.{l['take']}  +{l['late']:.1f}  {plain(text(l['key'], l['take']))}{'  (cut short)' if l['cut'] else ''}")
    span = events[-1][0] - events[0][0]; hours = max(span, 1) / 3600; talk = sum(seconds(l["key"], l["take"]) for l in d.log)
    print(f"\n{len(events)} asked, {len(d.log)} said, {sum(l['cut'] for l in d.log)} cut short; {len(d.log) / hours / 60:.1f} lines a minute, somebody speaks {talk / max(span, 1):.0%} of the time")
    for why, n in d.lost.most_common(): print(f"  {n:5d} lost: {why}") if n else None
    if d.missed: print("\nIMPORTANT and lost, look at every one (more \"wait\", or \"urgent\"): " + ", ".join(f"{k} {n}" for k, n in d.missed.most_common()))
    slow = sorted(((l["late"], ".".join(l["key"])) for l in d.log if l["late"] > 1 and l["prio"] >= IMPORTANT), reverse=True)
    if slow: print(f"important lines that had to wait more than 1 s: {len(slow)}, the longest {slow[0][0]:.1f} s ({slow[0][1]})")
    if span < 1200: print(f"\n{span / 60:.0f} minutes are too short to say how often a line is heard in an hour; describe an hour (hour.json)"); a.repeats = 1e9
    often = collections.Counter((*l["key"], l["take"]) for l in d.log); bad = [(n / hours, k) for k, n in often.items() if n / hours > a.repeats and n > 1]
    if bad: print(f"\nheard more than {a.repeats:g} times an hour at this rate:")
    for per, k in sorted(bad, reverse=True)[:15]: print(f"  {per:5.1f}  {k[0]}.{k[1]}.{k[2]}  {plain(text(k[:2], k[2]))}")
    if a.log:
        with open(a.log, "w", encoding="utf8", newline="") as f:
            w = csv.writer(f); w.writerow(["time", "id", "x", "y"])
            for t, sp, cue, *_ in events: w.writerow([t, f"event.{sp}.{cue}", "", ""])
            for l in d.log: w.writerow([l["time"], f"say.{'.'.join(l['key'])}", "", ""])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
