# Reproducing *-ity* / *-ness* suffix competition on open corpora — with a tokenizer coda

A small, reproducible corpus study of the rivalry between the borrowed (Romance)
nominalising suffix **-ity** and the native (Germanic) **-ness** in the history of
English, plus a present-day "coda" on how modern open-model tokenizers segment the
two suffixes.

It does two things prior work has not:

1. **Reproduce on open data (Gap 1).** Rodríguez-Puente (2020) and Rodríguez-Puente,
   Säily & Suomela (2022) showed *-ity* gained ground on *-ness* across Early Modern
   English using three *licensed* corpora (CED, PPCEME, CHELAR). We test whether the
   core diachronic trend reproduces on **freely available** corpora —
   **EEBO-TCP** (1473–1700), **ECCO-TCP** (18th c.), with **CLMET** and **Google
   Books Ngrams** as extensions toward the present.

2. **A synchronic tokenizer probe (coda).** We measure how clearly 12 open-model
   tokenizers isolate each suffix as a morpheme — a data-driven proxy for present-day
   morphological segmentability — and find a consistent **-ness > -ity** asymmetry,
   reproducing the known parsability difference (Hay & Baayen 2002).

> Perspective: **morphology** (suffix productivity). Type of study: **diachronic**
> with a synchronic coda. This repository accompanies the course paper for
> *History of the English Language* (FORE20029.01, Fudan University).

## Layout

```
src/extract.py          stream EEBO/ECCO from HF, extract per-text -ity/-ness type inventories (resumable)
src/typeratio.py        type-ratio per period + random-permutation trend test
src/tokenizer_probe.py  12-model seam-isolation metric (character-offset based)
src/ngrams.py           Google Books Ngrams -ity/-ness long-run trajectory  (TODO)
src/figures.py          regenerate all figures                              (TODO)
results/checkpoints/    per-text type inventories (JSONL) + resume state
results/tables/         computed statistics (JSON)
results/figures/        output figures (PNG)
REFERENCES.md           verified citations (papers, corpora, models, algorithms)
```

## Reproduce

```bash
pip install -r requirements.txt

# 1. historical extraction (resumable; run repeatedly until state stops advancing)
python src/extract.py --corpus eebo --years 1500 1700 --max-seconds 40 --resume
python src/extract.py --corpus ecco --years 1700 1800 --max-seconds 40 --resume

# 2. type ratio + significance
python src/typeratio.py

# 3. tokenizer coda (downloads 12 tokenizer.json files into tokenizers_cache/)
python src/download_tokenizers.py
python src/tokenizer_probe.py
```

## Data & licensing

No raw corpora or model files are committed. The code streams corpora from the
HuggingFace Hub at run time. EEBO-TCP / ECCO-TCP / CLMET / Google Books Ngrams and
the language models are each governed by their own licenses; the **code** here is MIT.

See `REFERENCES.md` for all citations. Method follows, and is indebted to,
Säily & Suomela's open TypeRatio approach (github.com/suomela/type-ratio).

## Honest limitations

Extraction is automated (regex + stoplist), so it cannot match the manual filtering
of the original studies; we therefore read this as a **robustness check on the overall
trend**, not a register-by-register reproduction. EEBO/ECCO transcriptions carry OCR
and spelling-variation noise. The tokenizer metric indexes *segmentability*, which is
adjacent to but not identical with Baayen-strict productivity.
