"""The rules of who may speak when, as a small model without an engine. Feed it what happens in a match and read what would be
said, what is lost, and how often each take is heard in an hour. Then port the class Director; it is meant to be read.

  python director.py lines.json rules.json events.csv --manifest voice/final/manifest.json --log said.csv

events.csv: time,speaker,cue      (seconds; one row for every moment at which the game would ask for a line)
rules.json: { "voice_of_god": ["announcer"],          speakers with a mouth of their own; everybody else shares the second one
              "rules": [ {"who": "announcer", "cue": "lap", "prio": 60, "chance": 1, "cooldown": 20, "delay": 0.4, "wait": 2},
                         {"who": "*", "cue": "overtake", "prio": 30, "chance": 0.4, "cooldown": 12, "delay": 0.1, "wait": 0.5} ] }
  prio 0-100; below 50 is chatter. delay = after the moment itself, so that the bang is heard first. wait = how long the line
  stays true once it is due. The first rule that fits counts. Needs numpy (through voicelib)."""
import argparse, collections, csv, json, random, sys
from fnmatch import fnmatch
from pathlib import Path
from voicelib import Line, file_name, plain, read_script

CHATTER = 50                    # below this a line is decoration
BETTER_BY = 25                  # so much more important must a line be to cut another one short
BREATH = (2.5, 1.5)             # seconds of silence before chatter: first mouth, second mouth
GAP = 4.                        # seconds between two lines of the shared mouth that are chatter


class Mouth:
    def __init__(self): self.queue, self.now, self.end, self.quiet = [], None, 0., -99.


class Director:
    def __init__(self, script, rules, seconds, rng):
        self.lines = {(sp, cue): texts for sp, s in script["speakers"].items() for cue, texts in s["lines"].items()}
        self.rules, self.gods, self.seconds, self.rng = rules["rules"], set(rules.get("voice_of_god", ["announcer"])), seconds, rng
        self.mouths = (Mouth(), Mouth()); self.bags, self.last, self.said_at = {}, {}, {}
        self.lost = collections.Counter(); self.log = []

    def ask(self, t, speaker, cue):
        """Something has happened. The line gets a place in the queue or is dropped at once."""
        rule = next((r for r in self.rules if fnmatch(speaker, r["who"]) and fnmatch(cue, r["cue"])), None); key = (speaker, cue)
        if rule is None or key not in self.lines: self.lost[f"{speaker}.{cue}: no rule or no line"] += 1; return
        if self.rng.random() > rule.get("chance", 1): self.lost["left out by chance"] += 1; return
        if t - self.said_at.get(key, -1e9) < rule.get("cooldown", 0): self.lost["cooldown"] += 1; return
        m = self.mouths[speaker not in self.gods]; due = t + rule.get("delay", 0)
        m.queue = [q for q in m.queue if q["key"] != key]                            # the newer news replaces the older
        m.queue.append(dict(key=key, prio=rule["prio"], due=due, until=due + rule.get("wait", 2), asked=t))
        if len(m.queue) > 6: m.queue.remove(min(m.queue, key=lambda q: q["prio"])); self.lost["queue full"] += 1

    def take(self, key):
        """A shuffled bag: no take comes again before all were heard, and never the same one twice running."""
        bag = self.bags.get(key)
        if not bag:
            bag = list(range(1, len(self.lines[key]) + 1)); self.rng.shuffle(bag)
            if len(bag) > 1 and bag[-1] == self.last.get(key): bag[0], bag[-1] = bag[-1], bag[0]
            self.bags[key] = bag
        self.last[key] = bag.pop(); return self.last[key]

    def tick(self, t):
        for m in self.mouths:
            if m.now and t >= m.end: m.now, m.quiet = None, m.end
            stale = [q for q in m.queue if t > q["until"]]; self.lost["came too late"] += len(stale); m.queue = [q for q in m.queue if t <= q["until"]]
        for i, m in enumerate(self.mouths):
            other = self.mouths[1 - i]; due = [q for q in m.queue if t >= q["due"]]
            if not due or other.now: continue                                        # never two voices at once
            best = max(due, key=lambda q: q["prio"])
            if i == 1 and any(t >= q["due"] for q in self.mouths[0].queue): continue   # the announcer has the next word
            if m.now:
                if best["prio"] < m.now["prio"] + BETTER_BY: continue
                self.log[-1]["cut"] = True; m.now, m.quiet = None, t                 # end the subtitle here as well
            elif best["prio"] < CHATTER and t - m.quiet < (max(BREATH[1], GAP) if i else BREATH[0]): continue
            m.queue.remove(best); n = self.take(best["key"]); m.now, m.end = best, t + self.seconds(best["key"], n) + .15; self.said_at[best["key"]] = t
            self.log.append(dict(time=t, key=best["key"], take=n, late=t - best["asked"], cut=False))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("script"); p.add_argument("rules"); p.add_argument("events"); p.add_argument("--manifest", help="of make_lines.py, for the true lengths"); p.add_argument("--log", help="writes what was said, for sound_log.py")
    p.add_argument("--repeats", type=float, default=4); p.add_argument("--seed", type=int, default=1); p.add_argument("--quiet", action="store_true", help="only the summary"); a = p.parse_args()
    script = read_script(a.script); rules = json.loads(Path(a.rules).read_text(encoding="utf-8-sig")); man = json.loads(Path(a.manifest).read_text(encoding="utf8")) if a.manifest else {}
    text = lambda key, n: script["speakers"][key[0]]["lines"][key[1]][n - 1]
    def seconds(key, n):
        m = man.get(file_name(Line(*key, n, "")))
        return m["speech_seconds"] if m else 1.2 + .29 * len(plain(text(key, n)).split())
    try:
        with open(a.events, encoding="utf-8-sig", newline="") as f: events = sorted((float(r["time"]), r["speaker"].strip(), r["cue"].strip()) for r in csv.DictReader(f))
    except (KeyError, ValueError) as e: sys.exit(f"{a.events}: every row needs time,speaker,cue ({e})")
    if not events: sys.exit(f"{a.events} is empty")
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
    often = collections.Counter((*l["key"], l["take"]) for l in d.log); bad = [(n / hours, k) for k, n in often.items() if n / hours > a.repeats and n > 1]
    if bad: print(f"\nheard more than {a.repeats:g} times an hour at this rate:")
    for per, k in sorted(bad, reverse=True)[:15]: print(f"  {per:5.0f}  {k[0]}.{k[1]}.{k[2]}  {plain(text(k[:2], k[2]))}")
    if a.log:
        with open(a.log, "w", encoding="utf8", newline="") as f:
            w = csv.writer(f); w.writerow(["time", "id", "x", "y"])
            for t, sp, cue in events: w.writerow([t, f"event.{sp}.{cue}", "", ""])
            for l in d.log: w.writerow([l["time"], f"say.{'.'.join(l['key'])}", "", ""])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8", errors="replace"); main()
