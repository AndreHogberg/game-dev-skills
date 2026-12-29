"""Order many pictures from an image service: job list in, pictures out, with a cost log and a cap that holds.

    python imagegen.py jobs.json                                         look only: lists the jobs, checks them, estimates the cost, buys nothing
    python imagegen.py jobs.json --buy --provider openai --model MODEL --key-file KEYFILE --ledger spend.jsonl --cap 5
    python imagegen.py --spent --ledger spend.jsonl                      what has been spent, per name

jobs.json   {"style": "sentences put in front of every prompt",  "refs": ["style/anchor.png"],
             "jobs": [{"out": "cast/baker/front.png", "prompt": "...", "refs": ["cast/baker/idea.png"],
                       "name": "baker", "size": "1024x1536", "quality": "high"}]}
            Paths are read from the folder of the job list, and the pictures are written there.
            ORDER OF PICTURES: first the job's own "refs", then the ones at the top (the style anchor). So in the prompt
            "image 1" is the job's first picture, and the anchor is the last one. The look-only run prints the numbers.
            "alone": true sends the job with its own refs and its own prompt only: no "style", no anchor. For everything
            that has to lie exactly on one picture: a sharpened head, a height map, a paint-over of a render.
            A job may refer to the "out" of an earlier job; it waits for that picture (a back view needs its front view).
            size: 1024x1536 for openai and for OpenAI models behind "openrouter"; else "2K 2:3" (resolution, then shape).
            "ref_px": longest edge of the references, default 1024. "extra": {...} goes into the request as it is,
            e.g. {"background": "transparent"}.

What it promises
  the key       only from --key-file or --key-env, which the owner names. It is never printed, logged or stored.
  the cap       before each order a reserve is written into the log; an order that could pass --cap (or --cap-name per
                name) is not sent. The log is shared and locked, so several programs may run beside each other.
  a crash       an order without an answer stays booked with its reserve: the picture may have been charged.
  your files    a picture that exists is kept, named, and not bought again. --again OUT buys that one again and moves
                the old picture into _rejected/ beside it. Beside every picture lies NAME.json with prompt, references, model,
                date and price: later you must be able to tell where each picture came from.

Prices change: for openai the three --price values are dollars per million tokens, compare them with the price page of
the day. Needs Pillow. Provider "openai" and "openrouter-chat" were used for real, "openrouter" is written after its
documentation (December 2026): buy ONE picture first and compare the log with the bill.
"""
import argparse, base64, collections, concurrent.futures as cf, datetime, io, json, os, sys, threading, time, urllib.error, urllib.request, uuid
from pathlib import Path
from PIL import Image

URL = {"openai": "https://api.openai.com/v1", "openrouter": "https://openrouter.ai/api/v1", "openrouter-chat": "https://openrouter.ai/api/v1"}


class Stop(Exception): """No further orders: cap, quota or key."""
class Refused(Exception): """This one picture failed, the others go on."""


class Ledger:
    """One line per event. 'open' books the reserve, 'paid' or 'free' with the same id replaces it."""
    def __init__(self, path): self.path, self.lock = Path(path), Path(str(path) + ".lock")

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(300):
            try: os.close(os.open(self.lock, os.O_CREAT | os.O_EXCL)); return self
            except (FileExistsError, PermissionError):
                try:
                    if time.time() - self.lock.stat().st_mtime > 60: self.lock.unlink()     # left behind by a crash
                except OSError: pass
                time.sleep(.1)
        raise Stop(f"the cost log is locked: {self.lock}")

    def __exit__(self, *_): self.lock.unlink(missing_ok=True)

    def rows(self):
        d = {}
        if self.path.exists():
            for n, line in enumerate(self.path.read_text("utf8").splitlines(), 1):
                if not line.strip(): continue
                try: r = json.loads(line); d[r["id"]] = {**d.get(r["id"], {}), **r}
                except (ValueError, KeyError): raise Stop(f"{self.path} line {n} cannot be read; repair it before you buy, the cap depends on it")
        return list(d.values())

    def add(self, **r):
        with self.path.open("a", encoding="utf8") as f: f.write(json.dumps(r) + "\n")

    def reserve(self, name, out, usd, cap, cap_name):
        with self:
            rows = self.rows(); total = sum(r["usd"] for r in rows); mine = sum(r["usd"] for r in rows if r.get("name") == name)
            if total + usd > cap: raise Stop(f"the cap of ${cap:.2f} would be passed: ${total:.2f} spent or reserved, this order may cost ${usd:.2f}")
            if cap_name and mine + usd > cap_name: raise Refused(f"the cap for {name} of ${cap_name:.2f} would be passed: ${mine:.2f} spent or reserved")
            i = uuid.uuid4().hex[:12]; self.add(id=i, state="open", name=name, out=out, usd=round(usd, 5), at=datetime.datetime.now().isoformat(timespec="seconds")); return i

    def settle(self, i, state, usd, **more):
        with self: self.add(id=i, state=state, usd=round(usd, 5), **more)


def shrink(path, px):
    """A reference as PNG bytes: transparent parts on grey (else they arrive black), no larger than needed."""
    im = Image.open(path).convert("RGBA"); g = Image.new("RGBA", im.size, (128, 128, 128, 255)); g.alpha_composite(im); im = g.convert("RGB")
    im.thumbnail((px, px), Image.LANCZOS); b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()


def post(url, key, body, kind, wait):
    """One request with patience for a busy service. Returns the answer as a dict."""
    for n in range(5):
        q = urllib.request.Request(url, body, {"Authorization": "Bearer " + key, "Content-Type": kind})
        try:
            with urllib.request.urlopen(q, timeout=600) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            t = e.read().decode("utf8", "replace").replace(key, "***")
            try: err = json.loads(t).get("error") or {}
            except ValueError: err = {}
            err = err if isinstance(err, dict) else {"message": str(err)}; code, msg = str(err.get("code") or ""), str(err.get("message") or t)[:300]
            if e.code == 402 and "in_flight_budget" in t and n < 4: time.sleep(wait * (n + 1)); continue
            if e.code in (401, 402, 403) or code in ("insufficient_quota", "billing_hard_limit_reached"): raise Stop(f"the service says {e.code} {code}: {msg}")
            if e.code in (408, 409, 429, 500, 502, 503, 504) and n < 4: time.sleep(wait * (n + 1)); continue
            raise Refused(f"{e.code} {code}: {msg}")
        except urllib.error.URLError as e:
            if isinstance(e.reason, (ConnectionRefusedError, OSError)) and not isinstance(e.reason, TimeoutError): raise Refused(f"the service was not reached: {e.reason}")
            raise


def order(a, key, prompt, job, refs):
    """Returns picture bytes, dollars (None when the service does not say), usage."""
    base, size, q = (a.base_url or URL[a.provider]).rstrip("/"), job["size"], job.get("quality", a.quality)
    if a.provider == "openai":
        f = {"model": a.model, "prompt": prompt, "size": size, "quality": q, "output_format": "png", **job.get("extra", {})}
        if refs:
            b = uuid.uuid4().hex; out = io.BytesIO()
            for k, v in f.items(): out.write(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
            for n, r in enumerate(refs): out.write(f'--{b}\r\nContent-Disposition: form-data; name="image[]"; filename="{n + 1}.png"\r\nContent-Type: image/png\r\n\r\n'.encode() + r + b"\r\n")
            out.write(f"--{b}--\r\n".encode()); j = post(base + "/images/edits", key, out.getvalue(), "multipart/form-data; boundary=" + b, a.wait)
        else: j = post(base + "/images/generations", key, json.dumps(f).encode(), "application/json", a.wait)
        u = j.get("usage") or {}; d = u.get("input_tokens_details") or {}
        usd = (d.get("text_tokens", 0) * a.price_text + d.get("image_tokens", 0) * a.price_image + u.get("output_tokens", 0) * a.price_out) / 1e6 if u else None
        pic = (j.get("data") or [{}])[0].get("b64_json")
    else:
        res, ratio = (size.split() + ["1:1"])[:2]; urls = [{"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(r).decode()}} for r in refs]
        if a.provider == "openrouter-chat":
            f = {"model": a.model, "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}] + urls}], "modalities": ["image", "text"],
                 "image_config": {"aspect_ratio": ratio, "image_size": res}, **job.get("extra", {})}
            j = post(base + "/chat/completions", key, json.dumps(f).encode(), "application/json", a.wait)
            m = (j.get("choices") or [{}])[0].get("message") or {}; pic = ((m.get("images") or [{}])[0].get("image_url") or {}).get("url"); pic = pic.split(",", 1)[1] if pic else None
        else:
            shape = {"size": size, "quality": q} if "x" in size else {"resolution": res, "aspect_ratio": ratio}
            f = {"model": a.model, "prompt": prompt, **shape, **({"input_references": urls} if urls else {}), **job.get("extra", {})}
            j = post(base + "/images", key, json.dumps(f).encode(), "application/json", a.wait); pic = (j.get("data") or [{}])[0].get("b64_json")
        u = j.get("usage") or {}; usd = u.get("cost")
    return (base64.b64decode(pic) if pic else None), (None if usd is None else float(usd)), u


def retire(p):
    """A picture that is replaced is kept: the next prompt is written while looking at the mistake."""
    d = p.parent / "_rejected"; d.mkdir(exist_ok=True); n = 1
    while (d / f"{p.stem}_{n}{p.suffix}").exists(): n += 1
    p.rename(d / f"{p.stem}_{n}{p.suffix}"); s = p.with_suffix(".json")
    if s.exists(): s.rename(d / f"{p.stem}_{n}.json")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs", nargs="?"); ap.add_argument("--buy", action="store_true", help="really order; without it nothing is sent")
    ap.add_argument("--provider", choices=list(URL), default="openai"); ap.add_argument("--model"); ap.add_argument("--base-url", help="another address with the same protocol")
    ap.add_argument("--key-file", help="text file that holds only the key"); ap.add_argument("--key-env", help="name of the variable that holds the key")
    ap.add_argument("--cap", type=float, help="dollars, everything in the log together; required with --buy"); ap.add_argument("--cap-name", type=float, help="dollars per name")
    ap.add_argument("--reserve", type=float, default=.25, help="dollars held back per order until the real price is known; must be more than one picture can cost"); ap.add_argument("--ledger", help="the cost log; required with --buy and --spent. ONE file for all job lists of the owner, the cap counts what stands in it")
    ap.add_argument("--estimate", type=float, default=.06, help="dollars per picture for the look-only run and where the service names no price"); ap.add_argument("--quality", default="high")
    ap.add_argument("--price-text", type=float, default=5); ap.add_argument("--price-image", type=float, default=8); ap.add_argument("--price-out", type=float, default=30)
    ap.add_argument("--only", nargs="*", help="only jobs whose out or name contains one of these words"); ap.add_argument("--again", nargs="*", default=[], help="out paths to buy again")
    ap.add_argument("--threads", type=int, default=2, help="orders at the same time; 1 when little money is left, because each order in flight holds a reserve"); ap.add_argument("--wait", type=float, default=8, help="seconds before a repeat when the service is busy"); ap.add_argument("--spent", action="store_true")
    a = ap.parse_args(); led = Ledger(a.ledger or os.devnull)
    if (a.spent or a.buy) and not a.ledger: ap.error("name the cost log with --ledger; it is one file for all orders")
    if a.spent:
        c = collections.defaultdict(lambda: [0, 0., 0])
        for r in led.rows(): x = c[r.get("name", "?")]; x[0] += 1; x[1] += r["usd"]; x[2] += r["state"] == "open"
        for n, (k, usd, o) in sorted(c.items(), key=lambda z: -z[1][1]): print(f"{n:24s} {k:4d} orders  ${usd:7.3f}" + (f"  ({o} without an answer, reserve still booked)" if o else ""))
        print(f"{'together':24s} {sum(x[0] for x in c.values()):4d} orders  ${sum(x[1] for x in c.values()):7.3f}"); return
    if not a.jobs: ap.error("name a job list, or --spent")
    root = Path(a.jobs).resolve().parent; spec = json.loads(Path(a.jobs).read_text("utf8")); jobs, seen, bad, kept = [], set(), [], []
    for j in spec["jobs"]:
        j = dict(j); j.setdefault("name", Path(j["out"]).parent.name or "all"); j.setdefault("size", "1024x1536" if a.provider == "openai" else "2K 2:3"); j["refs"] = j.get("refs", []) + ([] if j.get("alone") else spec.get("refs", []))
        j["text"] = (("" if j.get("alone") else spec.get("style", "") + "\n\n") + j["prompt"]).strip()
        if j["out"] in seen: bad.append(f"{j['out']}: ordered twice")
        seen.add(j["out"])
        if a.only and not any(w in j["out"] or w == j["name"] for w in a.only): continue
        if (root / j["out"]).exists() and j["out"] not in a.again: kept.append(j["out"]); continue
        for r in j["refs"]:
            if not (root / r).exists() and r not in {x["out"] for x in jobs}: bad.append(f"{j['out']}: reference {r} does not exist and no earlier job makes it")
        jobs.append(j)
    for x in a.again:
        if x not in seen: bad.append(f"--again {x}: no such job")
    try: spent = sum(r["usd"] for r in led.rows()) if a.ledger else 0.
    except Stop as e: sys.exit(str(e))
    print(f"{len(spec['jobs'])} jobs in the list, {len(jobs)} to do, about ${len(jobs) * a.estimate:.2f} at ${a.estimate:.3f} each" + (f"; spent so far ${spent:.2f}" if a.ledger else "") + (f" of ${a.cap:.2f}" if a.cap else ""))
    for k in kept: print(f"  kept, exists already: {k}   (buy it again: --again {k})")
    if bad: sys.exit("not started:\n  " + "\n  ".join(bad))
    if not a.buy:
        for j in jobs:
            print(f"  {j['out']}  {j['size']}  {len(j['text'])} characters" + ("  alone" if j.get("alone") else ""))
            for n, r in enumerate(j["refs"], 1): print(f"      image {n} = {r}" + ("" if (root / r).exists() else "   (made by an earlier job)"))
        print("nothing was ordered; add --buy to order"); return
    if not (a.model and a.cap and (a.key_file or a.key_env)): ap.error("--buy needs --model, --cap and --key-file or --key-env")
    key = (Path(a.key_file).read_text("utf8") if a.key_file else os.environ.get(a.key_env, "")).strip()
    if not key or any(c.isspace() for c in key): sys.exit("the key is empty or the file holds more than the key")
    halt, done = threading.Event(), {j["out"]: threading.Event() for j in jobs}

    def work(j):
        i = None
        try:
            for r in j["refs"]:
                if r in done and r != j["out"]: done[r].wait()
                if not (root / r).exists(): raise Refused(f"its reference {r} was not made")
            if halt.is_set(): return "not ordered"
            prompt = j["text"]; refs = [shrink(root / r, j.get("ref_px", 1024)) for r in j["refs"]]
            i = led.reserve(j["name"], j["out"], a.reserve, a.cap, a.cap_name)
            try: pic, usd, usage = order(a, key, prompt, j, refs)
            except (Refused, Stop) as e: led.settle(i, "free", 0, why=str(e)[:200]); raise
            usd = a.estimate if usd is None else usd; led.settle(i, "paid", usd, model=a.model, usage=usage)
            if not pic: raise Refused("no picture came back (refused or only text)")
            im = Image.open(io.BytesIO(pic)); im.load(); p = root / j["out"]; p.parent.mkdir(parents=True, exist_ok=True)
            if p.exists(): retire(p)
            im.save(p); p.with_suffix(".json").write_text(json.dumps(dict(prompt=prompt, refs=j["refs"], provider=a.provider, model=a.model, size=j["size"], quality=j.get("quality", a.quality), usd=round(usd, 4), date=str(datetime.date.today())), indent=1), "utf8")
            return f"ok {im.width}x{im.height} ${usd:.3f}"
        except Stop as e: halt.set(); return f"STOP {e}"
        except Refused as e: return f"FAILED {e}"
        except Exception as e: return f"FAILED {type(e).__name__}: {str(e).replace(key, '***')[:200]}" + ("; its reserve stays booked" if i else "")
        finally: done[j["out"]].set()

    ok = 0
    with cf.ThreadPoolExecutor(max(1, a.threads)) as ex:
        fs = {ex.submit(work, j): j for j in jobs}
        for f in cf.as_completed(fs): r = f.result(); ok += r.startswith("ok"); print(f"  {fs[f]['out']}: {r}", flush=True)
    print(f"{ok} of {len(jobs)} made; spent ${sum(r['usd'] for r in led.rows()):.3f} of ${a.cap:.2f}")
    if ok < len(jobs): sys.exit(1)


if __name__ == "__main__": main()
