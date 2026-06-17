"""Download the 12 open-model tokenizer.json files into tokenizers_cache/."""
import os, urllib.request

MODELS = {
    "GPT-2": "gpt2", "RoBERTa": "roberta-base", "BERT": "bert-base-uncased",
    "GPT-NeoX": "EleutherAI/gpt-neox-20b", "BLOOM": "bigscience/bloom-560m",
    "Falcon": "tiiuae/falcon-7b", "Qwen2.5": "Qwen/Qwen2.5-7B", "Qwen3": "Qwen/Qwen3-8B",
    "DeepSeek": "deepseek-ai/deepseek-llm-7b-base", "Mistral": "mistral-community/Mistral-7B-v0.2",
    "Phi-3": "microsoft/Phi-3-mini-4k-instruct", "OLMo2": "allenai/OLMo-2-1124-7B",
}

def main(out="tokenizers_cache"):
    os.makedirs(out, exist_ok=True)
    for label, repo in MODELS.items():
        dst = os.path.join(out, f"{label}.json")
        if os.path.exists(dst):
            print("have", label); continue
        url = f"https://huggingface.co/{repo}/resolve/main/tokenizer.json"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
            if data[:1] == b"{" and len(data) > 1000:
                open(dst, "wb").write(data); print("ok  ", label)
            else:
                print("skip", label, "(gated/html)")
        except Exception as e:
            print("fail", label, str(e)[:60])

if __name__ == "__main__":
    main()
