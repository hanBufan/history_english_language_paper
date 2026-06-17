# Verified References — Models, Tokenizer Algorithms, Corpora & Software

*All model/algorithm entries verified against arXiv by exact ID (June 2026). APA-style; finalize formatting in the paper.*

## Open models whose tokenizers we test (12)

- Radford, A., Wu, J., Child, R., Luan, D., Amodei, D., & Sutskever, I. (2019). *Language models are unsupervised multitask learners* (GPT-2). OpenAI technical report. *(not on arXiv — OpenAI report)*
- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *NAACL-HLT*. arXiv:1810.04805
- Liu, Y., Ott, M., Goyal, N., Du, J., Joshi, M., Chen, D., … Stoyanov, V. (2019). RoBERTa: A robustly optimized BERT pretraining approach. arXiv:1907.11692
- Black, S., Biderman, S., Hallahan, E., et al. (2022). GPT-NeoX-20B: An open-source autoregressive language model. arXiv:2204.06745
- BigScience Workshop (Le Scao, T., Fan, A., et al.) (2022). BLOOM: A 176B-parameter open-access multilingual language model. arXiv:2211.05100
- Almazrouei, E., Alobeidli, H., Alshamsi, A., et al. (2023). The Falcon series of open language models. arXiv:2311.16867
- Jiang, A. Q., Sablayrolles, A., Mensch, A., et al. (2023). Mistral 7B. arXiv:2310.06825
- DeepSeek-AI (2024). DeepSeek LLM: Scaling open-source language models with longtermism. arXiv:2401.02954
- Abdin, M., et al. (2024). Phi-3 technical report: A highly capable language model locally on your phone. arXiv:2404.14219
- Qwen Team (2024). Qwen2.5 technical report. arXiv:2412.15115
- OLMo Team (2024). 2 OLMo 2 Furious. arXiv:2501.00656
- Yang, A., et al. / Qwen Team (2025). Qwen3 technical report. arXiv:2505.09388

## Tokenizer algorithms (cite the method, not just the model)

- Schuster, M., & Nakajima, K. (2012). Japanese and Korean voice search. *ICASSP* (origin of WordPiece). *(IEEE — not arXiv)*
- Sennrich, R., Haddow, B., & Birch, A. (2016). Neural machine translation of rare words with subword units (BPE). *ACL*. arXiv:1508.07909
- Wu, Y., Schuster, M., Chen, Z., et al. (2016). Google's neural machine translation system: Bridging the gap between human and machine translation (WordPiece in practice). arXiv:1609.08144
- Kudo, T. (2018). Subword regularization: Improving neural network translation models with multiple subword candidates (Unigram LM). *ACL*. arXiv:1804.10959
- Kudo, T., & Richardson, J. (2018). SentencePiece: A simple and language independent subword tokenizer and detokenizer for neural text processing. *EMNLP*. arXiv:1808.06226
- HuggingFace `tokenizers` library (used to load all 12 tokenizers via `tokenizer.json`).

## Corpora (open / freely accessible)

- **EEBO-TCP** — Early English Books Online–Text Creation Partnership (texts 1473–1700; Phase I public domain). Accessed via HuggingFace `davidaulloa/eebo` (31,177 texts). **[CORE / confirmed streaming]**
- **ECCO-TCP** — Eighteenth Century Collections Online–TCP (public domain). HuggingFace `davidaulloa/ecco`, same pipeline as EEBO. **[extends window to ~1800; confirmed present]**
- **CLMET 3.1** — Corpus of Late Modern English Texts, 1710–1920 (De Smet, Diller & Tyrkkö). HuggingFace `biglam/clmet_3_1`. **[optional Late Modern fill]**
- **Google Books Ngrams v3 (English, 2020 ed.)** — 1500–2019 frequency series; bulk-downloadable from storage.googleapis.com/books/ngrams. **[optional long-run diachronic→present bridge]**
- Original (licensed, NOT used here, cited as what we replicate): CED (Kytö & Culpeper 2006); PPCEME (Kroch et al. 2004); CHELAR (Rodríguez-Puente et al. 2018).

## Our software / data (for the reproducibility repo)

- This study's analysis code + figure scripts (to be released; mirrors the open-methods ethos of Suomela's TypeRatio, github.com/suomela/type-ratio).
