# from __future__ import annotations

# from dataclasses import dataclass
# import re

# POS_WORDS = {
#     "جميل", "رائع", "ممتاز", "مذهل", "حلو", "روعة", "مذهلة",
#     "يسعد", "سعيد", "مفرح", "مبروك", "يعجبني", "عظيم", "بديع",
#     "رهيب", "مليح",
# }

# NEG_WORDS = {
#     "سيء", "سيئة", "كارثي", "خرا", "قبيح", "مزعج", "زفت", "غبي",
#     "سخيف", "مأساة", "خايب", "حزين", "محبط", "مقرف", "فاشل",
#     "بشع", "كارثة",
# }

# EXAGGERATION_MARKERS = {
#     "جدا", "جداً", "مرة", "بزاف", "كتير", "كثير", "أوي",
#     "للغاية", "للآخر", "حرفيا", "حرفياً", "تماماً", "تماما",
# }

# SARCASM_EMOJIS = re.compile(r"[😏🙄😒😂🤣😹]")
# PUNCTUATION_EXCESS = re.compile(r"([!?؟])\1{1,}|\.{3,}")

# RECOMMEND_PATTERNS = re.compile(
#     r"(أنصحك|ننصحك|نصيحة|جرب|ما\s+تضيعش|من\s+الأفضل|يستاهل|بنصحك)",
#     re.UNICODE,
# )

# RHETORICAL_PATTERNS = re.compile(
#     r"(أليس|هل|يعني|حقا|حقاً|واش|علاش|كيفاش|\?|؟|أما|لماذا|لماذا)",
#     re.UNICODE,
# )

# COMPARISON_PATTERNS = re.compile(
#     r"(مثل|كأن|كأنه|زي|بحال|كيف|أحسن\s+من|أسوأ\s+من|أكثر\s+من|أقل\s+من|يشبه)",
#     re.UNICODE,
# )

# NEGATION_PATTERNS = re.compile(
#     r"\b(ما|لا|لم|لن|ليس|مش|مو|ماشي)\b",
#     re.UNICODE,
# )


# @dataclass(frozen=True)
# class Indicator:
#     key: str
#     title: str
#     detail: str


# @dataclass(frozen=True)
# class SarcasmType:
#     key: str
#     label: str
#     icon: str
#     color: str


# SARCASM_TYPES: dict[str, SarcasmType] = {
#     "polarity": SarcasmType("polarity", "تناقض قطبية", "⚖️", "#3b82f6"),
#     "exaggeration": SarcasmType("exaggeration", "مبالغة", "🔥", "#ef4444"),
#     "rhetorical": SarcasmType("rhetorical", "سؤال بلاغي", "❓", "#8b5cf6"),
#     "comparison": SarcasmType("comparison", "مقارنة ساخرة", "🔀", "#06b6d4"),
# }


# def _tokenize(text: str) -> list[str]:
#     return re.findall(r"[\u0600-\u06FF]+", text)


# def extract_indicators(text: str) -> list[Indicator]:
#     tokens = _tokenize(text)
#     indicators: list[Indicator] = []

#     pos_hits = [tok for tok in tokens if tok in POS_WORDS]
#     neg_hits = [tok for tok in tokens if tok in NEG_WORDS]

#     if pos_hits and neg_hits:
#         indicators.append(Indicator(
#             key="sentiment_contrast",
#             title="تباين المشاعر",
#             detail=f"كلمات إيجابية ({', '.join(pos_hits[:3])}) مع سلبية ({', '.join(neg_hits[:3])})",
#         ))

#     # Negation followed by positive word → sarcasm pattern
#     if NEGATION_PATTERNS.search(text) and pos_hits:
#         indicators.append(Indicator(
#             key="negated_positive",
#             title="نفي الإيجابي",
#             detail="نفي مع كلمات إيجابية — نمط ساخر شائع",
#         ))

#     if SARCASM_EMOJIS.search(text):
#         indicators.append(Indicator(
#             key="sarcastic_emoji",
#             title="رموز تعبيرية ساخرة",
#             detail="رُصدت رموز مثل 😏🙄😒",
#         ))

#     if PUNCTUATION_EXCESS.search(text):
#         indicators.append(Indicator(
#             key="excess_punct",
#             title="ترقيم مفرط",
#             detail="علامات تعجب أو استفهام متكررة",
#         ))

#     if RECOMMEND_PATTERNS.search(text):
#         indicators.append(Indicator(
#             key="ironic_recommendation",
#             title="نمط توصية ساخر",
#             detail="عبارات توصية أو نصيحة ضمن سياق ساخر",
#         ))

#     if any(tok in EXAGGERATION_MARKERS for tok in tokens):
#         indicators.append(Indicator(
#             key="exaggeration_marker",
#             title="مؤشر مبالغة",
#             detail="كلمات تدل على المبالغة كـ (جداً، بزاف، للغاية)",
#         ))

#     return indicators


# def classify_sarcasm_type(text: str, indicators: list[Indicator]) -> SarcasmType:
#     scores: dict[str, int] = {
#         "polarity": 0,
#         "exaggeration": 0,
#         "rhetorical": 0,
#         "comparison": 0,
#     }

#     indicator_keys = {ind.key for ind in indicators}

#     if "sentiment_contrast" in indicator_keys or "negated_positive" in indicator_keys:
#         scores["polarity"] += 2
#     if "excess_punct" in indicator_keys or "exaggeration_marker" in indicator_keys:
#         scores["exaggeration"] += 2
#     if "ironic_recommendation" in indicator_keys:
#         scores["polarity"] += 1

#     tokens = _tokenize(text)
#     if any(tok in EXAGGERATION_MARKERS for tok in tokens):
#         scores["exaggeration"] += 1

#     if RHETORICAL_PATTERNS.search(text):
#         scores["rhetorical"] += 2

#     if COMPARISON_PATTERNS.search(text):
#         scores["comparison"] += 2

#     best_key = max(scores, key=lambda k: scores[k])
#     if scores[best_key] == 0:
#         best_key = "polarity"

#     return SARCASM_TYPES[best_key]
"""
Sarcasm indicator extraction and type classification.
"""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import List

# ── Indicator dataclass ────────────────────────────────────────────────────────


@dataclass
class Indicator:
    title: str    # short Arabic label
    detail: str   # explanation of why it was flagged
    icon: str

# ── SarcasmType dataclass ──────────────────────────────────────────────────────


@dataclass
class SarcasmType:
    label: str    # Arabic label
    icon: str
    color: str    # CSS colour for the badge


# ── Lexicons ───────────────────────────────────────────────────────────────────
_POS_WORDS = [
    "رائع", "رائعة", "ممتاز", "جميل", "عظيم", "مذهل", "أفضل", "خيال",
    "باهي", "مليح", "حلو", "روعة", "لذيذ",
]
_NEG_WORDS = [
    "انتظار", "سيء", "سيئة", "فشل", "كارثة", "مستحيل", "ولم", "لم يأتِ",
    "ما جا", "ما كان", "خايب", "محبط", "مقرف", "فاشل", "مزعج",
]
_SARCASM_EMOJIS = ["😏", "😒", "🙄", "😑", "😤", "💀", "😂", "🤣", "😆"]
_REC_VERBS = ["أنصح", "أوصي", "ننصح", "جرب", "أوصيكم"]
_DARIJA_SARCASM = ["واش راك", "واش هذا",
                   "معقولة", "زعما", "هذا هو", "عادي والله"]

_ARABIC_RE = re.compile(r"[\u0600-\u06FF]+")


# ── Main extractor ─────────────────────────────────────────────────────────────
def extract_indicators(text: str) -> List[Indicator]:
    found: List[Indicator] = []

    # 1. Sarcastic emoji
    for e in _SARCASM_EMOJIS:
        if e in text:
            found.append(Indicator(
                title="إيموجي ساخر · Emoji sarcastique",
                detail=f"وُجد الإيموجي الساخر: {e}",
                icon=e,
            ))
            break

    # 2. Polarity contrast
    pos_hits = [w for w in _POS_WORDS if w in text]
    neg_hits = [w for w in _NEG_WORDS if w in text]
    if pos_hits and neg_hits:
        found.append(Indicator(
            title="تناقض إيجابي / سلبي · Contraste de polarité",
            detail=f"إيجابي: ({', '.join(pos_hits)}) ↔ سلبي: ({', '.join(neg_hits)})",
            icon="⚡",
        ))

    # 3. Ironic recommendation
    verb_hits = [v for v in _REC_VERBS if v in text]
    if verb_hits and neg_hits:
        found.append(Indicator(
            title="توصية ساخرة · Recommandation ironique",
            detail=f"فعل التوصية '{verb_hits[0]}' في سياق سلبي",
            icon="🎭",
        ))

    # 4. Excessive punctuation
    if re.search(r"(!{2,}|\?{2,}|\.{3,}|؟{2,})", text):
        found.append(Indicator(
            title="ترقيم مبالغ فيه · Ponctuation excessive",
            detail="تكرار علامات التعجب أو الاستفهام أو النقاط",
            icon="‼️",
        ))

    # 5. Darija sarcasm markers
    for phrase in _DARIJA_SARCASM:
        if phrase in text:
            found.append(Indicator(
                title="مؤشر دارجة ساخر · Marqueur darija ironique",
                detail=f"عبارة دارجية ساخرة: «{phrase}»",
                icon="🗣️",
            ))
            break

    return found


# ── Type classifier ────────────────────────────────────────────────────────────
def classify_sarcasm_type(text: str, indicators: List[Indicator]) -> SarcasmType:
    titles = " ".join(i.title for i in indicators)

    if "تناقض" in titles or (
        any(w in text for w in _POS_WORDS) and any(
            w in text for w in _NEG_WORDS)
    ):
        return SarcasmType(label="تناقض الاستقطاب", icon="⚡", color="#dc2626")

    if re.search(r"أفضل.*العالم|رقم.*قياسي|بطل.*كل|الأكثر.*في", text):
        return SarcasmType(label="مبالغة", icon="📢", color="#d97706")

    if re.search(r"\?.*$|هل.*؟|وهل.*؟|أليس.*؟", text):
        return SarcasmType(label="سؤال بلاغي", icon="❓", color="#7c3aed")

    if re.search(r"مثل|كـ|أشبه|يشبه", text):
        return SarcasmType(label="مقارنة ساخرة", icon="🔍", color="#0284c7")

    if "توصية" in titles:
        return SarcasmType(label="توصية ساخرة", icon="🎭", color="#be185d")

    return SarcasmType(label="سخرية عامة", icon="😏", color="#64748b")
