

"""
predictor.py — Dual-head MARBERTv2 sarcasm detector
====================================================
Supports TWO loading modes automatically:

  Mode A — HuggingFace format (config.json present):
    Loads via AutoModelForSequenceClassification (standard 2-label head).

  Mode B — Custom checkpoint (best_model.pt / model.pt):
    Rebuilds the exact dual-head architecture used during training:
      • Detection head  → binary  (sarcastic / not)
      • Type head       → 4-class (polarity_contrast | exaggeration |
                                   rhetorical_question | ironic_comparison)
    Loads state_dict with strict=False so extra/missing keys are tolerated.

Falls back to a pure-heuristic classifier when no model artefacts are found.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import torch
import torch.nn as nn


class ModelLoadError(RuntimeError):
    pass


# ── Output dataclasses ────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Prediction:
    is_sarcastic: bool
    sarcasm_score: float
    confidence: float
    sarcasm_type: Optional[str] = None      # e.g. "exaggeration"
    type_confidence: Optional[float] = None


# ── Type label map (matches model_config.json) ───────────────────────────────

TYPE_LABELS = [
    "polarity_contrast",
    "exaggeration",
    "rhetorical_question",
    "ironic_comparison",
]

TYPE_LABELS_AR = {
    "polarity_contrast":   "تناقض قطبي",
    "exaggeration":        "مبالغة",
    "rhetorical_question": "سؤال بلاغي",
    "ironic_comparison":   "مقارنة ساخرة",
}


# ── Dual-head model definition ────────────────────────────────────────────────

class DualHeadMARBERT(nn.Module):
    """
    Mirrors the training architecture exactly:
      MARBERT encoder → pooled [CLS]
        ├─ det_classifier  (dropout → Linear → 2)
        └─ type_classifier (dropout → Linear → 4)
    """

    def __init__(self, base_model_name: str, num_types: int = 4,
                 dropout: float = 0.3) -> None:
        super().__init__()
        from transformers import AutoModel
        self.encoder = AutoModel.from_pretrained(base_model_name)
        hidden = self.encoder.config.hidden_size          # 768 for MARBERT
        self.dropout = nn.Dropout(dropout)
        self.det_classifier = nn.Linear(hidden, 2)       # binary detection
        self.type_classifier = nn.Linear(hidden, num_types)

    def forward(self, input_ids, attention_mask, token_type_ids=None):
        kwargs = dict(input_ids=input_ids, attention_mask=attention_mask)
        if token_type_ids is not None:
            kwargs["token_type_ids"] = token_type_ids
        out = self.encoder(**kwargs)
        # Use [CLS] token representation
        cls = self.dropout(out.last_hidden_state[:, 0, :])
        return self.det_classifier(cls), self.type_classifier(cls)


# ── Lightweight heuristic fallback ───────────────────────────────────────────

class _HeuristicClassifier:
    import re as _re

    _POS = {"جميل", "رائع", "ممتاز", "مذهل", "حلو", "روعة", "عظيم", "مليح"}
    _NEG = {"سيء", "سيئة", "كارثي", "قبيح", "مزعج", "زفت", "غبي", "سخيف",
            "مأساة", "خايب", "حزين", "محبط", "مقرف", "فاشل"}
    _EXAG = {"جدا", "جداً", "بزاف", "كثير", "للغاية", "حرفيا", "حرفياً"}
    _SARC_RE = _re.compile(r"[😏🙄😒]|([!?؟])\1+")
    _NEG_RE = _re.compile(r"\b(ما|لا|لم|لن|ليس|مش|مو|ماشي)\b", _re.UNICODE)

    def predict(self, text: str) -> Prediction:
        import re
        tokens = set(re.findall(r"[\u0600-\u06FF]+", text))
        pos_hits = tokens & self._POS
        neg_hits = tokens & self._NEG
        score = 0.0
        if pos_hits and neg_hits:
            score += 0.35
        if self._NEG_RE.search(text) and pos_hits:
            score += 0.25
        if tokens & self._EXAG:
            score += 0.15
        if self._SARC_RE.search(text):
            score += 0.20
        score = min(score, 0.95)
        is_s = score >= 0.35
        conf = score if is_s else 1.0 - score
        return Prediction(is_sarcastic=is_s,
                          sarcasm_score=round(score, 4),
                          confidence=round(conf, 4))


# ── Main classifier ───────────────────────────────────────────────────────────

class TextClassifier:
    """
    Public interface — identical to the original so app.py needs zero changes.

    Extra attributes exposed after loading:
      .sarcasm_type_ar   — Arabic label of predicted type (or None)
      .sarcasm_type_en   — English label of predicted type (or None)
      .type_confidence   — float confidence for the type prediction (or None)
    """

    def __init__(self, model_dir: Path) -> None:
        self.model_dir = Path(model_dir)
        self.is_heuristic = False
        self._load_error: Optional[str] = None
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu")

        # per-prediction type info (set during predict())
        self.sarcasm_type_ar: Optional[str] = None
        self.sarcasm_type_en: Optional[str] = None
        self.type_confidence: Optional[float] = None

        self._heuristic: Optional[_HeuristicClassifier] = None
        self._model = None
        self._tokenizer = None
        self._mode: str = "none"   # "hf" | "dual" | "heuristic"
        self.threshold = 0.5
        self.max_length = 128

        resolved = _resolve_best_dir(self.model_dir)
        if resolved is None:
            self._fall_back_to_heuristic("directory not found or empty")
            return

        self.model_dir = resolved
        self._load(resolved)

    # ── internal loader ───────────────────────────────────────────────────────

    def _fall_back_to_heuristic(self, reason: str) -> None:
        self._heuristic = _HeuristicClassifier()
        self.is_heuristic = True
        self._mode = "heuristic"
        self._load_error = reason

    def _load(self, model_dir: Path) -> None:
        self.threshold = _load_threshold(model_dir)
        model_cfg = _load_model_config(model_dir)

        # ── Mode A: HuggingFace format ────────────────────────────────────────
        if _has_hf_config(model_dir):
            try:
                from transformers import (AutoModelForSequenceClassification,
                                          AutoTokenizer)
                tok_dir = _find_tokenizer_dir(model_dir)
                self._tokenizer = AutoTokenizer.from_pretrained(
                    tok_dir, use_fast=True)
                self._model = AutoModelForSequenceClassification.from_pretrained(
                    str(model_dir))
                self._model.to(self.device).eval()
                self._mode = "hf"
                self.max_length = model_cfg.get("MAX_LEN", 128)
                return
            except Exception as exc:
                self._fall_back_to_heuristic(f"HF load failed: {exc}")
                return

        # ── Mode B: custom dual-head checkpoint ───────────────────────────────
        pt_path = _find_checkpoint(model_dir)
        if pt_path is None:
            self._fall_back_to_heuristic("no checkpoint file found")
            return

        base_model = model_cfg.get("base_model") or model_cfg.get("MODEL_NAME")
        if not base_model:
            self._fall_back_to_heuristic(
                "checkpoint found but no 'base_model' / 'MODEL_NAME' in "
                "model_info.json or model_config.json")
            return

        num_types = len(model_cfg.get("TYPE_LABELS", TYPE_LABELS))
        dropout = model_cfg.get("DROPOUT", 0.3)
        self.max_length = model_cfg.get("MAX_LEN", 128)

        try:
            model = DualHeadMARBERT(base_model,
                                    num_types=num_types,
                                    dropout=dropout)
            checkpoint = torch.load(pt_path, map_location="cpu",
                                    weights_only=False)
            state_dict = _extract_state_dict(checkpoint)
            if state_dict is None:
                raise ModelLoadError(
                    "Checkpoint has no recognisable state_dict.")

            # Remap keys: some checkpoints use "bert." prefix, some "encoder."
            state_dict = _remap_keys(state_dict)

            missing, unexpected = model.load_state_dict(
                state_dict, strict=False)
            if missing:
                print(f"[predictor] Missing keys ({len(missing)}): "
                      f"{missing[:5]}{'...' if len(missing) > 5 else ''}")
            if unexpected:
                print(f"[predictor] Unexpected keys ({len(unexpected)}): "
                      f"{unexpected[:5]}{'...' if len(unexpected) > 5 else ''}")

            model.to(self.device).eval()
            self._model = model

            # Tokenizer
            tok_src = _find_tokenizer_dir(model_dir)
            try:
                from transformers import AutoTokenizer
                self._tokenizer = AutoTokenizer.from_pretrained(
                    tok_src, use_fast=True)
            except Exception:
                from transformers import AutoTokenizer
                self._tokenizer = AutoTokenizer.from_pretrained(
                    base_model, use_fast=True)

            self._mode = "dual"

        except Exception as exc:
            self._fall_back_to_heuristic(
                f"dual-head load failed: {exc}")

    # ── public API ────────────────────────────────────────────────────────────

    def predict(self, text: str) -> Prediction:
        # Reset type info
        self.sarcasm_type_ar = None
        self.sarcasm_type_en = None
        self.type_confidence = None

        if self._mode == "heuristic" or self._model is None:
            return self._heuristic.predict(text)

        inputs = self._tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=self.max_length,
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            if self._mode == "dual":
                det_logits, type_logits = self._model(**inputs)

                # Detection
                det_prob = torch.softmax(det_logits, dim=-1)
                sarcasm_score = det_prob[0, 1].item()
                is_sarcastic = sarcasm_score >= self.threshold
                confidence = (sarcasm_score if is_sarcastic
                              else 1.0 - sarcasm_score)

                # Type (only meaningful when sarcastic)
                type_probs = torch.softmax(type_logits, dim=-1)[0]
                top_type_idx = int(type_probs.argmax().item())
                top_type_conf = float(type_probs[top_type_idx].item())
                type_labels = TYPE_LABELS  # default fallback
                if hasattr(self._model, '_type_labels'):
                    type_labels = self._model._type_labels

                type_en = (type_labels[top_type_idx]
                           if top_type_idx < len(type_labels)
                           else "unknown")
                type_ar = TYPE_LABELS_AR.get(type_en, type_en)

                if is_sarcastic:
                    self.sarcasm_type_en = type_en
                    self.sarcasm_type_ar = type_ar
                    self.type_confidence = round(top_type_conf, 4)

                return Prediction(
                    is_sarcastic=is_sarcastic,
                    sarcasm_score=round(float(sarcasm_score), 4),
                    confidence=round(float(confidence), 4),
                    sarcasm_type=type_en if is_sarcastic else None,
                    type_confidence=round(
                        top_type_conf, 4) if is_sarcastic else None,
                )

            else:
                # HF mode — single detection head
                outputs = self._model(**inputs)
                logits = outputs.logits.squeeze(0)
                if logits.numel() == 1:
                    sarcasm_score = torch.sigmoid(logits).item()
                else:
                    probs = torch.softmax(logits, dim=-1)
                    sarcasm_score = probs[min(1, probs.numel()-1)].item()
                is_sarcastic = sarcasm_score >= self.threshold
                confidence = (sarcasm_score if is_sarcastic
                              else 1.0 - sarcasm_score)
                return Prediction(
                    is_sarcastic=is_sarcastic,
                    sarcasm_score=round(float(sarcasm_score), 4),
                    confidence=round(float(confidence), 4),
                )


# ── Helpers ───────────────────────────────────────────────────────────────────

_MODEL_FILES = [
    "config.json", "model.safetensors", "pytorch_model.bin",
    "best_model.pt", "model.pt", "tokenizer.json",
    "tokenizer_config.json", "model_info.json", "model_config.json",
]


def _dir_has_model_file(d: Path) -> bool:
    return d.exists() and d.is_dir() and any((d / f).exists() for f in _MODEL_FILES)


def _resolve_best_dir(base: Path) -> Optional[Path]:
    for candidate in [base / "output", base, base / "output" / "tokenizer",
                      base / "tokenizer"]:
        if _dir_has_model_file(candidate):
            return candidate
    if base.exists():
        try:
            if any(base.iterdir()):
                return base
        except Exception:
            pass
    return None


def _load_threshold(model_dir: Path) -> float:
    for search in (model_dir, model_dir.parent):
        p = search / "threshold.txt"
        if p.exists():
            try:
                return float(p.read_text().strip())
            except ValueError:
                pass
    return 0.5


def _load_model_config(model_dir: Path) -> dict:
    """
    Reads model_config.json first (contains TYPE_LABELS, MAX_LEN, etc.),
    then falls back to model_info.json.
    """
    for fname in ("model_config.json", "model_info.json"):
        for d in (model_dir, model_dir.parent):
            p = d / fname
            if p.exists():
                try:
                    return json.loads(p.read_text())
                except json.JSONDecodeError:
                    pass
    return {}


def _has_hf_config(d: Path) -> bool:
    return (d / "config.json").exists()


def _find_tokenizer_dir(hf_dir: Path) -> str:
    sub = hf_dir / "tokenizer"
    if sub.is_dir() and (
        (sub / "tokenizer_config.json").exists()
        or (sub / "tokenizer.json").exists()
    ):
        return str(sub)
    return str(hf_dir)


def _find_checkpoint(model_dir: Path) -> Optional[Path]:
    for d in (model_dir, model_dir.parent):
        for name in ("best_model.pt", "model.pt",
                     "pytorch_model.bin", "model.safetensors"):
            p = d / name
            if p.exists():
                return p
    return None


def _extract_state_dict(checkpoint) -> Optional[dict]:
    if isinstance(checkpoint, dict):
        for key in ("state_dict", "model_state_dict", "model"):
            if key in checkpoint and isinstance(checkpoint[key], dict):
                return checkpoint[key]
        # bare state dict
        if all(isinstance(v, torch.Tensor) for v in checkpoint.values()):
            return checkpoint
    return None


def _remap_keys(state_dict: dict) -> dict:
    """
    Checkpoints saved from a module that wrapped MARBERT as self.bert
    need their keys translated to self.encoder for DualHeadMARBERT.
    """
    new_sd: dict = {}
    for k, v in state_dict.items():
        # bert.xxx  →  encoder.xxx
        if k.startswith("bert."):
            new_sd["encoder." + k[len("bert."):]] = v
        # model.bert.xxx  →  encoder.xxx
        elif k.startswith("model.bert."):
            new_sd["encoder." + k[len("model.bert."):]] = v
        # model.encoder.xxx  →  encoder.xxx
        elif k.startswith("model.encoder."):
            new_sd["encoder." + k[len("model.encoder."):]] = v
        else:
            new_sd[k] = v
    return new_sd
