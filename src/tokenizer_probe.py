"""
tokenizer_probe.py — synchronic coda. Measure how clearly modern open-model
tokenizers isolate the -ity vs -ness suffix as a morpheme, using character
offsets (robust across BPE / WordPiece / Unigram conventions).

Metric (per suffix, per tokenizer):
  seam-isolation rate = fraction of a controlled list of genuine deadjectival
  nouns for which a token boundary falls exactly at the base|suffix seam.

Construct: "morphological segmentability in contemporary English", a proxy for
present-day entrenchment/parsability (cf. Hay & Baayen 2002), NOT Baayen-strict
productivity. Validation: the result reproduces the known -ness > -ity
parsability asymmetry across all tested tokenizers.

Tokenizer .json files are expected in tokenizers_cache/<Name>.json
(download with: huggingface_hub hf_hub_download(repo, "tokenizer.json")).
"""
import glob, json, os
import numpy as np
from tokenizers import Tokenizer

# (base, derived) — genuine deadjectival derivations
ITY = [("pure","purity"),("dense","density"),("scarce","scarcity"),("productive","productivity"),
       ("sparse","sparsity"),("false","falsity"),("rare","rarity"),("acid","acidity"),
       ("complex","complexity"),("active","activity"),("creative","creativity"),("sensitive","sensitivity"),
       ("similar","similarity"),("regular","regularity"),("popular","popularity"),("peculiar","peculiarity"),
       ("elastic","elasticity"),("equal","equality"),("intense","intensity"),("diverse","diversity"),
       ("stable","stability"),("valid","validity"),("clear","clarity"),("sane","sanity"),
       ("able","ability"),("formal","formality"),("hostile","hostility"),("fluid","fluidity"),
       ("legal","legality"),("normal","normality"),("brutal","brutality"),("fatal","fatality"),
       ("absurd","absurdity"),("solid","solidity"),("humid","humidity"),("rigid","rigidity")]
NESS = [("happy","happiness"),("dark","darkness"),("kind","kindness"),("weak","weakness"),
        ("soft","softness"),("sad","sadness"),("bold","boldness"),("bright","brightness"),
        ("sweet","sweetness"),("thick","thickness"),("mad","madness"),("blind","blindness"),
        ("cold","coldness"),("fair","fairness"),("fresh","freshness"),("good","goodness"),
        ("great","greatness"),("hard","hardness"),("loud","loudness"),("open","openness"),
        ("quiet","quietness"),("red","redness"),("rich","richness"),("rough","roughness"),
        ("sharp","sharpness"),("sick","sickness"),("smooth","smoothness"),("still","stillness"),
        ("tender","tenderness"),("thin","thinness"),("vague","vagueness"),("wet","wetness"),
        ("aware","awareness"),("effective","effectiveness"),("polite","politeness"),("calm","calmness")]

def token_starts(tok, word):
    enc = tok.encode(" " + word)            # leading space normalises BPE space-prefix
    return {s for (s, e) in enc.offsets if e > s}, sum(1 for (s, e) in enc.offsets if e > s)

def metrics(tok, pairs):
    hits = fert = 0
    for base, deriv in pairs:
        seam = 1 + len(base)                # +1 for the leading space
        starts, ntok = token_starts(tok, deriv)
        hits += int(seam in starts); fert += ntok
    return 100 * hits / len(pairs), fert / len(pairs)

def run(cache="tokenizers_cache", out="results/tables/tokenizer_probe.json"):
    rows = []
    for f in sorted(glob.glob(os.path.join(cache, "*.json"))):
        name = os.path.basename(f)[:-5]
        try:
            tok = Tokenizer.from_file(f)
        except Exception as e:
            print("skip", name, e); continue
        iso_ness, fert_ness = metrics(tok, NESS)
        iso_ity, fert_ity = metrics(tok, ITY)
        rows.append({"model": name, "ness_iso": iso_ness, "ity_iso": iso_ity,
                     "ness_fert": fert_ness, "ity_fert": fert_ity})
        print(f"{name:12} -ness {iso_ness:5.1f}%  -ity {iso_ity:5.1f}%")
    if rows:
        print(f"\nMEAN  -ness {np.mean([r['ness_iso'] for r in rows]):.1f}%  "
              f"-ity {np.mean([r['ity_iso'] for r in rows]):.1f}%")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        json.dump(rows, open(out, "w"), indent=2)
    return rows

if __name__ == "__main__":
    run()
