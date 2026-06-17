"""
sample.py — the EEBO/ECCO JSONL is date-ordered, so streaming from the start
is front-loaded to early texts. To get a fair sample across the whole period,
we issue HTTP Range requests at many byte offsets spread across the file, read a
window at each, and parse the complete records inside it.

This yields an unbiased spread across the corpus (hence across time) in a few
runs. Output uses the same per-text JSONL schema as extract.py.

Usage:
    python src/sample.py --corpus eebo --years 1500 1700 --windows 30 --seed 1
"""
import argparse, json, os, random, sys, time, urllib.request
from extract import SOURCES, record_from  # reuse parsing

def file_size(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    return int(urllib.request.urlopen(req, timeout=60).headers["Content-Length"])

def read_window(url, offset, nbytes):
    req = urllib.request.Request(url, headers={"Range": f"bytes={offset}-{offset+nbytes-1}",
                                               "User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=120).read()

def records_in(window):
    # drop partial first line and partial last line; parse the rest
    parts = window.split(b"\n")
    for line in parts[1:-1]:
        line = line.strip()
        if line.startswith(b"{"):
            try:
                yield json.loads(line)
            except Exception:
                continue

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", choices=SOURCES, required=True)
    ap.add_argument("--years", nargs=2, type=int, default=[1500, 1700])
    ap.add_argument("--windows", type=int, default=30)
    ap.add_argument("--win-bytes", type=int, default=2_000_000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-seconds", type=float, default=24.0)
    ap.add_argument("--outdir", default="results/run2")
    args = ap.parse_args()
    kind, url = SOURCES[args.corpus]
    if kind != "jsonl":
        print("sample.py supports the jsonl source (eebo) only", file=sys.stderr); return

    os.makedirs(args.outdir, exist_ok=True)
    out = os.path.join(args.outdir, f"{args.corpus}_sampled.jsonl")
    seen_path = os.path.join(args.outdir, f"{args.corpus}_sampled_offsets.json")
    used = set(json.load(open(seen_path))) if os.path.exists(seen_path) else set()

    size = file_size(url)
    lo, hi = args.years
    rng = random.Random(args.seed)
    t0 = time.time(); n_new = 0
    fout = open(out, "a", encoding="utf-8")
    for _ in range(args.windows):
        off = rng.randrange(0, max(1, size - args.win_bytes))
        bucket = off // args.win_bytes
        if bucket in used:
            continue
        used.add(bucket)
        try:
            win = read_window(url, off, args.win_bytes)
        except Exception as e:
            print("win fail", e, file=sys.stderr); continue
        for rec in records_in(win):
            r = record_from(rec, lo, hi)
            if r:
                r["corpus"] = args.corpus
                fout.write(json.dumps(r) + "\n"); n_new += 1
        if time.time() - t0 > args.max_seconds:
            break
    fout.flush(); fout.close()
    json.dump(sorted(used), open(seen_path, "w"))
    print(f"[sample] corpus={args.corpus} new_texts={n_new} windows_used={len(used)} "
          f"file_size={size/1e9:.2f}GB elapsed={time.time()-t0:.1f}s -> {out}", file=sys.stderr)

if __name__ == "__main__":
    main()
