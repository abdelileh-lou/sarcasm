# """
# Dialect detector: classifies Arabic text as 'darija' (Maghrebi dialect)
# or 'fusha' (Modern Standard Arabic / Fusha).

# Uses a keyword-based heuristic approach. Replace with a trained model
# if higher accuracy is required.
# """

# from __future__ import annotations

# import re
# from dataclasses import dataclass

# # ---------------------------------------------------------------------------
# # Darija (Algerian / Moroccan) lexicon
# # ---------------------------------------------------------------------------
# DARIJA_TOKENS: set[str] = {
#     # Algerian / Moroccan common words
#     "واش", "راني", "راهو", "راهي", "بزاف", "مليح", "كيفاش", "علاش",
#     "فين", "وين", "كيما", "بالك", "حتى", "عندي", "عندك", "عنده",
#     "عندنا", "نتا", "نتي", "هوما", "هي", "هو", "نحنا", "انا",
#     "يزي", "برك", "درك", "دابا", "غير", "كاين", "كانش", "مكاش",
#     "ماشي", "زعما", "بصح", "وليت", "رحت", "جيت", "قلت", "درت",
#     "تبان", "يبان", "شحال", "قداش", "منين", "فاش", "علاه", "حتاه",
#     "تاع", "تاعي", "تاعك", "بلا", "ولا", "وإلا", "يلا", "هاك",
#     "هاكا", "هذا", "هدا", "هذي", "هدي", "هاذ", "زيد", "خدم",
#     "خدمة", "حوايج", "خوك", "خوها", "باباه", "ماماه", "صاحبي",
#     "نروح", "نجي", "نقول", "نشوف", "ولد", "بنت", "درب", "حوش",
#     "بكري", "دروك", "برشا", "شوية", "قليل", "شويا",
#     # French loanwords commonly used in Darija
#     "سيرا", "مرسي", "بيسار", "بيزا",
# }

# # ---------------------------------------------------------------------------
# # Fusha / MSA exclusive tokens (very rare in Darija)
# # ---------------------------------------------------------------------------
# FUSHA_TOKENS: set[str] = {
#     "إن", "إذا", "حيث", "لكن", "بينما", "عندما", "حتى", "لأن",
#     "بسبب", "ومع", "ذلك", "هذا", "هذه", "أولئك", "الذي", "التي",
#     "الذين", "اللواتي", "منذ", "خلال", "بعد", "قبل", "أمام",
#     "ورائ", "تحت", "فوق", "بين", "وسط", "أثناء",
#     "يقول", "يعتقد", "يرى", "يذهب", "يأتي", "يعود",
#     "قال", "أكد", "أشار", "أوضح", "أعلن", "تحدث",
#     "المؤتمر", "الحكومة", "الدولة", "الوطن", "الأمة",
#     "السياسة", "الاقتصاد", "المجتمع", "التعليم",
# }

# # ---------------------------------------------------------------------------
# # Regex helpers
# # ---------------------------------------------------------------------------
# _ARABIC_WORD = re.compile(r"[\u0600-\u06FF]+")


# @dataclass(frozen=True)
# class DialectResult:
#     label: str        # "darija" | "fusha"
#     confidence: float  # 0.0 – 1.0
#     darija_hits: int
#     fusha_hits: int


# def detect_dialect(text: str) -> DialectResult:
#     """Return the most likely dialect for the given Arabic text."""
#     tokens = _ARABIC_WORD.findall(text)
#     if not tokens:
#         return DialectResult(label="fusha", confidence=0.5,
#                              darija_hits=0, fusha_hits=0)

#     darija_hits = sum(1 for t in tokens if t in DARIJA_TOKENS)
#     fusha_hits = sum(1 for t in tokens if t in FUSHA_TOKENS)

#     total = darija_hits + fusha_hits
#     if total == 0:
#         return DialectResult(label="fusha", confidence=0.5,
#                              darija_hits=0, fusha_hits=0)

#     darija_ratio = darija_hits / total
#     if darija_ratio >= 0.5:
#         return DialectResult(
#             label="darija",
#             confidence=round(darija_ratio, 3),
#             darija_hits=darija_hits,
#             fusha_hits=fusha_hits,
#         )
#     else:
#         fusha_ratio = fusha_hits / total
#         return DialectResult(
#             label="fusha",
#             confidence=round(fusha_ratio, 3),
#             darija_hits=darija_hits,
#             fusha_hits=fusha_hits,
#         )
"""
Dialect detector: classifies Arabic text as 'darija' (Maghrebi dialect)
or 'fusha' (Modern Standard Arabic).
Uses a keyword-based heuristic. Replace with a trained model for higher accuracy.
"""
from __future__ import annotations
import re
from dataclasses import dataclass

DARIJA_TOKENS: set[str] = {
    "واش", "راني", "راهو", "راهي", "بزاف", "مليح", "كيفاش", "علاش",
    "فين", "وين", "كيما", "بالك", "حتى", "عندي", "عندك", "عنده",
    "عندنا", "نتا", "نتي", "هوما", "هي", "هو", "نحنا", "انا",
    "يزي", "برك", "درك", "دابا", "غير", "كاين", "كانش", "مكاش",
    "ماشي", "زعما", "بصح", "وليت", "رحت", "جيت", "قلت", "درت",
    "تبان", "يبان", "شحال", "قداش", "منين", "فاش", "علاه", "حتاه",
    "تاع", "تاعي", "تاعك", "بلا", "ولا", "وإلا", "يلا", "هاك",
    "هاكا", "هذا", "هدا", "هذي", "هدي", "هاذ", "زيد", "خدم",
    "خدمة", "حوايج", "خوك", "خوها", "باباه", "ماماه", "صاحبي",
    "نروح", "نجي", "نقول", "نشوف", "ولد", "بنت", "درب", "حوش",
    "بكري", "دروك", "برشا", "شوية", "قليل", "شويا",
    "سيرا", "مرسي", "بيسار", "بيزا",
}

FUSHA_TOKENS: set[str] = {
    "إن", "إذا", "حيث", "لكن", "بينما", "عندما", "حتى", "لأن",
    "بسبب", "ومع", "ذلك", "هذا", "هذه", "أولئك", "الذي", "التي",
    "الذين", "اللواتي", "منذ", "خلال", "بعد", "قبل", "أمام",
    "ورائ", "تحت", "فوق", "بين", "وسط", "أثناء",
    "يقول", "يعتقد", "يرى", "يذهب", "يأتي", "يعود",
    "قال", "أكد", "أشار", "أوضح", "أعلن", "تحدث",
    "المؤتمر", "الحكومة", "الدولة", "الوطن", "الأمة",
    "السياسة", "الاقتصاد", "المجتمع", "التعليم",
}

_ARABIC_WORD = re.compile(r"[\u0600-\u06FF]+")


@dataclass(frozen=True)
class DialectResult:
    label: str          # "darija" | "fusha"
    confidence: float   # 0.0 – 1.0
    darija_hits: int
    fusha_hits: int


def detect_dialect(text: str) -> DialectResult:
    tokens = _ARABIC_WORD.findall(text)
    if not tokens:
        return DialectResult(label="fusha", confidence=0.5, darija_hits=0, fusha_hits=0)
    darija_hits = sum(1 for t in tokens if t in DARIJA_TOKENS)
    fusha_hits = sum(1 for t in tokens if t in FUSHA_TOKENS)
    total = darija_hits + fusha_hits
    if total == 0:
        return DialectResult(label="fusha", confidence=0.5, darija_hits=0, fusha_hits=0)
    darija_ratio = darija_hits / total
    if darija_ratio >= 0.5:
        return DialectResult(label="darija", confidence=round(darija_ratio, 3),
                             darija_hits=darija_hits, fusha_hits=fusha_hits)
    fusha_ratio = fusha_hits / total
    return DialectResult(label="fusha", confidence=round(fusha_ratio, 3),
                         darija_hits=darija_hits, fusha_hits=fusha_hits)
