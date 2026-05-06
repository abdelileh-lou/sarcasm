# predictor.py  — drop this file alongside your Streamlit app
# Required files: best_model.pt, tokenizer/, label_config.json
# pip install torch transformers

import json, torch, torch.nn as nn
from transformers import AutoTokenizer, AutoModel

class _MARBERTSarcasm(nn.Module):
    def __init__(self, model_name, num_types=4, dropout=0.3):
        super().__init__()
        self.backbone    = AutoModel.from_pretrained(model_name)
        H                = self.backbone.config.hidden_size
        self.drop        = nn.Dropout(dropout)
        self.norm        = nn.LayerNorm(H)
        self.head_detect = nn.Linear(H, 2)
        self.head_type   = nn.Linear(H, num_types)

    def forward(self, input_ids, attention_mask, token_type_ids):
        out = self.backbone(input_ids=input_ids,
                            attention_mask=attention_mask,
                            token_type_ids=token_type_ids)
        cls = self.norm(self.drop(out.last_hidden_state[:, 0, :]))
        return self.head_detect(cls), self.head_type(cls)


class SarcasmPredictor:
    INDICATOR_RULES = {
        "polarity_contrast"  : ["إيجابية سطحية مقابل واقع سلبي",   "Positive surface vs negative reality"],
        "exaggeration"       : ["مبالغة في التعبير",                "Hyperbolic / exaggerated language"],
        "rhetorical_question": ["سؤال بلاغي ساخر",                  "Rhetorical sarcastic question"],
        "ironic_comparison"  : ["تشبيه ساخر / مقارنة طنزية",        "Ironic simile or comparison"],
    }
    SARC_EMOJIS = {"😏","😒","🙄","😂","😭","🤣","💀","☠️"}

    def __init__(self, model_dir: str = "."):
        import os
        cfg_path = os.path.join(model_dir, "label_config.json")
        ckpt_path = os.path.join(model_dir, "best_model.pt")
        tok_path  = os.path.join(model_dir, "tokenizer")

        with open(cfg_path, encoding="utf-8") as f:
            cfg = json.load(f)

        self.id2type  = {int(k): v for k, v in cfg["ID2TYPE"].items()}
        self.max_len  = cfg["MAX_LEN"]
        self.device   = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.tokenizer = AutoTokenizer.from_pretrained(tok_path)
        self.model     = _MARBERTSarcasm(
            model_name=cfg["MODEL_NAME"], dropout=cfg["DROPOUT"]
        )
        state = torch.load(ckpt_path, map_location=self.device)
        # strip loss weights stored in state_dict
        state = {k: v for k, v in state.items()
                 if not k.startswith("loss_")}
        self.model.load_state_dict(state, strict=False)
        self.model.to(self.device).eval()

    def _indicators(self, text, sarcasm_type):
        rules = list(self.INDICATOR_RULES.get(sarcasm_type, []))
        found = []
        if any(e in text for e in self.SARC_EMOJIS):
            found.append("🔸 Sarcasm emoji detected")
        if "؟" in text or "?" in text:
            found.append("🔸 Question form")
        if "!!" in text or "!!!" in text:
            found.append("🔸 Emphatic punctuation")
        if rules:
            found.append(f"🔸 {rules[0]}")   # Arabic label
            found.append(f"🔸 {rules[1]}")   # English label
        return found

    @torch.no_grad()
    def predict(self, text: str) -> dict:
        enc = self.tokenizer(
            text, max_length=self.max_len,
            padding="max_length", truncation=True, return_tensors="pt"
        )
        enc = {k: v.to(self.device) for k, v in enc.items()}
        if "token_type_ids" not in enc:
            enc["token_type_ids"] = torch.zeros_like(enc["input_ids"])

        logits_d, logits_t = self.model(**enc)
        probs_d = torch.softmax(logits_d, 1)[0]
        probs_t = torch.softmax(logits_t, 1)[0]

        is_sarcastic   = probs_d[1].item() > 0.5
        confidence     = probs_d[1].item() if is_sarcastic else probs_d[0].item()
        type_id        = int(probs_t.argmax())
        type_label     = self.id2type[type_id] if is_sarcastic else None
        type_conf      = float(probs_t[type_id]) if is_sarcastic else None
        all_type_probs = {self.id2type[i]: float(probs_t[i]) for i in range(4)}
        indicators     = self._indicators(text, type_label) if is_sarcastic else []

        return {
            "is_sarcastic"   : is_sarcastic,
            "confidence"     : round(confidence, 4),
            "sarcasm_type"   : type_label,
            "type_confidence": round(type_conf, 4) if type_conf else None,
            "all_type_probs" : all_type_probs,
            "indicators"     : indicators,
        }

    def predict_batch(self, texts: list) -> list:
        return [self.predict(t) for t in texts]