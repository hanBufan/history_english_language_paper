"""
extract.py — stream an open historical corpus (EEBO-TCP / ECCO-TCP) and extract,
per text, the *types* of -ity and -ness nouns it contains.

Output: a JSONL where each line is one text:
    {"corpus": "eebo", "year": 1623, "period": "1600-1649",
     "n_words": 41233, "ity": ["purity","gravity",...], "ness": ["holiness",...]}

This per-text record is exactly what typeratio.py needs to build type-accumulation
curves and run the random-subcorpus permutation test (Säily & Suomela 2009).

Two source formats, no heavy deps:
  * EEBO  -> raw eebo.jsonl streamed over HTTP with byte-Range resume.
  * ECCO  -> single parquet shard, downloaded once, iterated with pyarrow.

Extraction is AUTOMATED and approximate (regex + stoplist); we read results as a
robustness check on the overall trend, not a register-level reproduction.

Usage:
    python src/extract.py --corpus eebo --years 1500 1700 --max-seconds 40 --resume
    python src/extract.py --corpus ecco --years 1700 1800 --max-seconds 40 --resume
"""
import argparse, io, json, os, re, sys, time, urllib.request

SOURCES = {
    "eebo": ("jsonl",   "https://huggingface.co/datasets/davidaulloa/eebo/resolve/main/eebo.jsonl"),
    "ecco": ("parquet", "https://huggingface.co/datasets/davidaulloa/ecco/resolve/main/data/train-00000-of-00001.parquet"),
}

def period_of(year):
    if year is None: return None
    lo = (year // 50) * 50
    return f"{lo}-{lo+49}"

YEAR_BRACKET = re.compile(r"\[(1[45678]\d{2})\]")
YEAR_ANY = re.compile(r"\b(1[45678]\d{2})\b")
def parse_year(s):
    if not s: return None
    m = YEAR_BRACKET.search(s) or YEAR_ANY.search(s)
    return int(m.group(1)) if m else None

TILDE = str.maketrans("āēīōūãẽĩõũſ", "aeiouaeious")  # incl. long-s ſ -> s
WORD = re.compile(r"[a-z]+")
def words(text):
    return WORD.findall(text.lower().translate(TILDE))

# Optional modern-dictionary filter: keeps only canonical types that are real
# present-day English words, which removes OCR garbage (abity, absuity) and
# u/v spelling variants (actiuity). Symmetric across both suffixes, so the
# type-RATIO it feeds is robust; absolute counts undercount early variants
# (a stated limitation). Falls back to "keep all" if wordfreq is unavailable.
try:
    from wordfreq import zipf_frequency
    from functools import lru_cache
    @lru_cache(maxsize=200000)
    def _known(w):
        return zipf_frequency(w, "en") > 0
    DICT_FILTER = True
except Exception:
    def _known(w):
        return True
    DICT_FILTER = False

STOP_ITY = {"city","pity","entity","deity","parity","cavity","polity","laity",
            "amity","enmity","suavity","verity","gaiety","nicety","sanctity"}
STOP_NESS = {"witness","business","harness","highness"}

# Early Modern orthographic variants of each suffix, longest first (plurals first).
# We normalise the *suffix* spelling so e.g. charitie/charity and goodnesse/goodness
# collapse to one type. Base-spelling variation (u/v, i/j, doubling) is left as noise
# and is a stated limitation.
ITY_SUF = ("ities", "ityes", "itie", "itye", "ity")
NESS_SUF = ("nesses", "nesse", "ness")

def norm_ity(w):
    for suf in ITY_SUF:
        if w.endswith(suf):
            base = w[:-len(suf)]
            if len(base) >= 2:
                cand = base + "ity"
                if cand in STOP_ITY or not _known(cand):
                    return None
                return cand
    return None

def norm_ness(w):
    for suf in NESS_SUF:
        if w.endswith(suf):
            base = w[:-len(suf)]
            if len(base) >= 2:
                cand = base + "ness"
                if cand in STOP_NESS or not _known(cand):
                    return None
                return cand
    return None

def record_from(rec, lo, hi):
    yr = parse_year(rec.get("publication_date"))
    if yr is None or not (lo <= yr <= hi):
        return None
    ws = words(rec.get("text") or "")
    if not ws:
        return None
    ity = sorted({c for c in (norm_ity(w) for w in ws) if c})
    ness = sorted({c for c in (norm_ness(w) for w in ws) if c})
    if not (ity or ness):
        return None
    return {"year": yr, "period": period_of(yr), "n_words": len(ws),
            "ity": ity, "ness": ness}

# ---------------- JSONL streaming with byte-range resume ----------------
def iter_jsonl(url, start_byte):
    req = urllib.request.Request(url, headers={"Range": f"bytes={start_byte}-",
                                               "User-Agent": "Mozilla/5.0"})
    resp = urllib.request.urlopen(req, timeout=120)
    buf = b""; consumed = start_byte
    while True:
        chunk = resp.read(1 << 20)
        if not chunk:
            break
        buf += chunk
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            consumed += len(line) + 1
            if line.strip():
                yield json.loads(line), consumed

# ---------------- parquet (download once, iterate) ----------------
def iter_parquet(url, cache_path):
    import pyarrow.parquet as pq
    if not os.path.exists(cache_path):
        os.makedirs(os.path.dirname(cache_path), exist_ok=True)
        urllib.request.urlretrieve(url, cache_path)
    pf = pq.ParquetFile(cache_path)
    idx = 0
    for b in range(pf.num_row_groups):
        tbl = pf.read_row_group(b).to_pylist()
        for rec in tbl:
            idx += 1
            yield rec, idx

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", choices=SOURCES, required=True)
    ap.add_argument("--years", nargs=2, type=int, default=[1500, 1700])
    ap.add_argument("--max-seconds", type=float, default=40.0)
    ap.add_argument("--max-texts", type=int, default=10**9)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--outdir", default="results/checkpoints")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    out_jsonl = os.path.join(args.outdir, f"{args.corpus}_types.jsonl")
    state_path = os.path.join(args.outdir, f"{args.corpus}_state.json")
    kind, url = SOURCES[args.corpus]

    state = {"pos": 0, "done": False}
    if args.resume and os.path.exists(state_path):
        loaded = json.load(open(state_path))
        state["pos"] = loaded.get("pos", 0)
        state["done"] = loaded.get("done", False)
    if state.get("done"):
        print(f"[skip] {args.corpus} already fully processed", file=sys.stderr); return

    lo, hi = args.years
    t0 = time.time(); n_new = 0; last_pos = state["pos"]
    fout = open(out_jsonl, "a", encoding="utf-8")

    if kind == "jsonl":
        src = iter_jsonl(url, state["pos"])
    else:
        src = iter_parquet(url, "data/cache/ecco.parquet")
        # for parquet, "pos" is a row index to skip to
        skip_to = state["pos"]

    try:
        for rec, pos in src:
            if kind == "parquet" and pos <= state["pos"]:
                continue
            last_pos = pos
            r = record_from(rec, lo, hi)
            if r:
                r["corpus"] = args.corpus
                fout.write(json.dumps(r) + "\n"); n_new += 1
            if time.time() - t0 > args.max_seconds or n_new >= args.max_texts:
                break
        else:
            state["done"] = True
    except Exception as e:
        print(f"[warn] stream error: {e}", file=sys.stderr)

    fout.flush(); fout.close()
    state["pos"] = last_pos
    json.dump(state, open(state_path, "w"))
    print(f"[done] corpus={args.corpus} pos={last_pos} new_texts={n_new} "
          f"done={state['done']} elapsed={time.time()-t0:.1f}s -> {out_jsonl}",
          file=sys.stderr)

if __name__ == "__main__":
    main()
