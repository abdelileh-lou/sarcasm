

# from pathlib import Path
# import datetime
# import streamlit as st

# from utils.detector import detect_dialect
# from utils.indicators import classify_sarcasm_type, extract_indicators
# from utils.predictor import TextClassifier, ModelLoadError

# # ── APP_DIR = folder where app.py lives ──────────────────────────────────────
# APP_DIR = Path(__file__).resolve().parent

# # ── Model path resolution ─────────────────────────────────────────────────────


# def resolve_model_dir(name: str) -> Path:
#     candidates = [
#         APP_DIR / "models" / name,
#         APP_DIR / "models" / name / "output",
#         APP_DIR.parent / name,
#         APP_DIR.parent / name / "output",
#     ]
#     parent = APP_DIR
#     for _ in range(4):
#         parent = parent.parent
#         candidates.append(parent / name)
#         candidates.append(parent / name / "output")

#     def has_artifacts(p: Path) -> bool:
#         if not p.exists() or not p.is_dir():
#             return False
#         wanted = [
#             "config.json", "tokenizer.json", "tokenizer_config.json",
#             "model.safetensors", "pytorch_model.bin",
#             "best_model.pt", "model.pt",
#         ]
#         for filename in wanted:
#             if (p / filename).exists():
#                 return True
#             if (p / "output" / filename).exists():
#                 return True
#         try:
#             return any(p.iterdir())
#         except Exception:
#             return False

#     for candidate in candidates:
#         if has_artifacts(candidate):
#             return candidate

#     return APP_DIR / "models" / name


# # ── UPDATED MODEL SPECS ───────────────────────────────────────────────────────
# MODEL_SPECS = {
#     "fusha": {
#         "name":        "MARBERTv2 — فصحى",
#         "dialect_ar":  "العربية الفصحى",
#         "path":        resolve_model_dir("fusha_model"),
#         "short":       "فصحى",
#         "description": "Modern Standard Arabic · MARBERTv2 + Asymmetric Focal Loss",
#     },
#     "darija": {
#         "name":        "MARBERTv2 — دارجة (V1)",
#         "dialect_ar":  "الدارجة المغربية",
#         # Updated to your specific path
#         "path":        Path("/home/abdelileh-louhichi/Documents/sdia/Wanlp/sarcasm/darija_model1"),
#         "short":       "دارجة",
#         "description": "Maghrebi Darija · Intensity Option C (Scale 1-5)",
#     },
# }

# EXAMPLE_SENTENCES = [
#     ("😂", "خدمة رائعة، انتظرت ساعتين ولم يأتِ أحد"),
#     ("🍽️", "أفضل مطعم في العالم وانتظرنا 3 ساعات"),
#     ("⏱️", "تهانيّا، حطمتم الرقم القياسي في الانتظار ‼️"),
#     ("🌿", "شكراً حريط على المساعدة الرائعة"),
#     ("🌤️", "الطقس اليوم جميل جداً، يوم مثالي للنزهة"),
# ]

# TYPE_ICONS = {
#     "polarity_contrast":   "⚡",
#     "exaggeration":        "🔥",
#     "rhetorical_question": "❓",
#     "ironic_comparison":   "🔄",
# }
# TYPE_COLORS = {
#     "polarity_contrast":   "#ef4444",
#     "exaggeration":        "#f97316",
#     "rhetorical_question": "#8b5cf6",
#     "ironic_comparison":   "#3b82f6",
# }


# @st.cache_resource(show_spinner=False)
# def load_classifier(path_str: str) -> TextClassifier:
#     return TextClassifier(Path(path_str))


# # ── Page config ───────────────────────────────────────────────────────────────
# st.set_page_config(
#     page_title="كاشف السخرية العربية",
#     page_icon="🔍",
#     layout="wide",
#     initial_sidebar_state="collapsed",
# )

# # ── CSS ───────────────────────────────────────────────────────────────────────
# st.markdown("""
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@300;400;500;700;800&display=swap');
# @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&display=swap');

# :root {
#     --bg:      #f0ede6;
#     --surface: #e8e4dc;
#     --card:    #1a1a1a;
#     --border:  #d4cfc6;
#     --text:    #1a1a1a;
#     --muted:   #7a746c;
#     --green:   #00c27a;
#     --red:     #ff4444;
#     --mono:    'IBM Plex Mono', monospace;
#     --sans:    'Tajawal', sans-serif;
# }

# html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main, .block-container {
#     background: var(--bg) !important;
#     color: var(--text) !important;
#     font-family: var(--sans) !important;
#     padding-top: 0 !important;
# }
# [data-testid="stSidebar"]  { display: none !important; }
# #MainMenu, footer, header  { visibility: hidden; }
# .block-container {
#     padding: 0 2rem 3rem 2rem !important;
#     max-width: 860px !important;
#     margin: auto;
# }

# .topnav {
#     display: flex; justify-content: space-between; align-items: center;
#     padding: 1.1rem 0 1rem 0; border-bottom: 1px solid var(--border);
#     margin-bottom: 1.4rem; direction: rtl;
# }
# .topnav-title  { font-size: 1.25rem; font-weight: 800; letter-spacing: -.4px; }
# .topnav-sub    { font-family: var(--mono); font-size: .64rem; color: var(--muted); line-height: 1.6; text-align: left; }
# .pill          { display: inline-flex; align-items: center; gap: .3rem; padding: .22rem .65rem; border-radius: 999px; font-size: .7rem; font-weight: 600; font-family: var(--mono); border: 1.5px solid currentColor; }
# .pill-demo     { color: var(--green); }
# .pill-model    { color: var(--muted); }

# .chip-row      { display: flex; flex-wrap: wrap; gap: .45rem; justify-content: flex-end; margin-bottom: 1.1rem; direction: rtl; }
# .chip          { background: #fff; border: 1px solid var(--border); border-radius: 999px; padding: .28rem .85rem; font-size: .82rem; color: var(--text); font-family: var(--sans); white-space: nowrap; }

# .stButton > button {
#     background: var(--card) !important; color: #f0ede6 !important;
#     border: none !important; border-radius: 10px !important;
#     font-family: var(--sans) !important; font-size: .95rem !important;
#     font-weight: 700 !important; padding: .5rem 1.4rem !important;
# }

# textarea, .stTextArea textarea {
#     background: var(--card) !important; color: #f0ede6 !important;
#     border: none !important; border-radius: 0 0 12px 12px !important;
#     font-family: var(--sans) !important; font-size: 1.05rem !important;
#     direction: rtl !important; text-align: right !important;
# }

# .input-topbar {
#     background: var(--card); border-radius: 12px 12px 0 0;
#     padding: .85rem 1.4rem .3rem 1.4rem;
#     display: flex; justify-content: space-between; direction: rtl;
# }
# .input-topbar span { font-family: var(--mono); font-size: .75rem; color: #888; }

# .res-card {
#     background: var(--card); border-radius: 16px;
#     padding: 1.4rem 1.6rem; margin-bottom: .9rem;
#     direction: rtl; position: relative; overflow: hidden; color: #fff;
# }
# .res-verdict   { font-size: 2rem; font-weight: 800; margin-bottom: .15rem; }
# .res-verdict.s { color: var(--red); }
# .res-verdict.n { color: var(--green); }
# .res-big-icon  { position: absolute; left: 1.4rem; top: 50%; transform: translateY(-50%); font-size: 4.5rem; opacity: .12; }

# .panel         { background: #fff; border: 1px solid var(--border); border-radius: 14px; padding: 1rem 1.25rem; margin-bottom: .9rem; direction: rtl; text-align: right; }
# .panel-title   { font-family: var(--mono); font-size: .7rem; color: var(--muted); letter-spacing: .08em; text-transform: uppercase; margin-bottom: .7rem; }

# .stats-grid    { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: .65rem; margin-bottom: .9rem; }
# .stat-box      { background: #fff; border: 1px solid var(--border); border-radius: 12px; padding: .8rem 1rem; text-align: center; }
# .stat-val      { font-size: 1.4rem; font-weight: 700; }
# .stat-lbl      { font-size: .75rem; color: var(--muted); }

# .dialect-badge {
#     display: inline-flex; align-items: center; gap: .35rem;
#     padding: .25rem .75rem; border-radius: 999px;
#     font-size: .78rem; font-weight: 600; border: 1.5px solid; margin-bottom: .7rem;
# }
# .db-darija { border-color: #60a5fa; color: #1d4ed8; background: #eff6ff; }
# .db-fusha  { border-color: #a78bfa; color: #6d28d9; background: #f5f3ff; }

# /* Intensity Stars Styling */
# .intensity-stars { color: #f97316; font-size: 1.4rem; letter-spacing: 2px; }
# </style>
# """, unsafe_allow_html=True)

# # ── Session state ─────────────────────────────────────────────────────────────
# for key, default in [("history", []), ("_stage", ""), ("model_key", "fusha")]:
#     if key not in st.session_state:
#         st.session_state[key] = default

# if st.session_state._stage:
#     st.session_state.input_text = st.session_state._stage
#     st.session_state._stage = ""

# # ── UI Header ─────────────────────────────────────────────────────────────────
# st.markdown("""
# <div class="topnav">
#   <div style="display:flex;gap:.45rem;align-items:center;">
#     <span class="pill pill-demo">● Option C Active</span>
#     <span class="pill pill-model">darija_model1</span>
#   </div>
#   <div style="text-align:right">
#     <div class="topnav-title">كاشف السخرية العربية</div>
#     <div class="topnav-sub">ARABIC SARCASM DETECTION · SCALE 1-5 MODULE</div>
#   </div>
# </div>
# """, unsafe_allow_html=True)

# # ── Chips & Model Selector ────────────────────────────────────────────────────
# st.markdown('<div class="chip-row">' + "".join(
#     f'<span class="chip">{e} {s}</span>' for e, s in EXAMPLE_SENTENCES) + "</div>", unsafe_allow_html=True)

# model_choice = st.radio(
#     "model", options=["fusha", "darija"],
#     format_func=lambda x: "📖 MSA" if x == "fusha" else "🗣️ Darija Model1",
#     horizontal=True, label_visibility="collapsed"
# )

# # ── Input ─────────────────────────────────────────────────────────────────────
# text = st.text_area("text_input", key="input_text", height=120,
#                     placeholder="اكتب النص هنا...", label_visibility="collapsed")
# col_a, col_c, _ = st.columns([2, 1, 5])
# analyze = col_a.button("← تحليل", type="primary", use_container_width=True)
# if col_c.button("مسح ×", use_container_width=True):
#     st.session_state._stage = " "
#     st.rerun()

# # ── ANALYSIS LOGIC ────────────────────────────────────────────────────────────
# if analyze:
#     if not text.strip():
#         st.warning("⚠️ يرجى إدخال نص.")
#     else:
#         spec = MODEL_SPECS[model_choice]
#         try:
#             clf = load_classifier(str(spec["path"]))
#             pred = clf.predict(text)
#         except Exception as e:
#             st.error(f"Error: {e}")
#             st.stop()

#         is_s = pred.is_sarcastic
#         conf = pred.confidence
#         s_score = pred.sarcasm_score

#         # Dialect Detection
#         dialect = detect_dialect(text)
#         db_cls = "db-darija" if dialect.label == "darija" else "db-fusha"
#         st.markdown(
#             f'<span class="dialect-badge {db_cls}">اللهجة: {dialect.label}</span>', unsafe_allow_html=True)

#         # ── Main Result Card ──────────────────────────────────────────────────
#         vc = "s" if is_s else "n"
#         st.markdown(f"""
#         <div class="res-card">
#           <div class="res-verdict {vc}">{"نص ساخر 😏" if is_s else "نص عادي ✅"}</div>
#           <div class="res-sub">اليقين: {conf*100:.0f}%</div>
#         </div>
#         """, unsafe_allow_html=True)

#         # ── OPTION C: Intensity Display (Only for Darija) ──────────────────────
#         if is_s and model_choice == "darija":
#             # Map 0-1 score to 1-5 scale
#             intensity = min(5, max(1, round(s_score * 5)))
#             stars = "★" * intensity + "☆" * (5 - intensity)
#             st.markdown(f"""
#             <div class="panel" style="border-right: 5px solid #f97316;">
#               <div class="panel-title">Option C: شدة السخرية (Intensity)</div>
#               <div style="display:flex; align-items:center; gap:15px;">
#                 <span class="intensity-stars">{stars}</span>
#                 <span style="font-size:1.5rem; font-weight:800;">{intensity} / 5</span>
#               </div>
#               <div style="font-size:0.8rem; color:var(--muted); margin-top:5px;">
#                 مقياس حدة التهكم (من 1 إلى 5) بناءً على بيانات darija_model1
#               </div>
#             </div>
#             """, unsafe_allow_html=True)

#         # ── Stats & Indicators ────────────────────────────────────────────────
#         st.markdown(f"""
#         <div class="stats-grid">
#           <div class="stat-box"><div class="stat-val">{s_score*100:.0f}%</div><div class="stat-lbl">ساخر</div></div>
#           <div class="stat-box"><div class="stat-val">{(1-s_score)*100:.0f}%</div><div class="stat-lbl">عادي</div></div>
#           <div class="stat-box"><div class="stat-val">{len(text.split())}</div><div class="stat-lbl">كلمات</div></div>
#         </div>
#         """, unsafe_allow_html=True)

#         # ── Footer Panel ──────────────────────────────────────────────────────
#         st.markdown(f"""
#         <div class="panel">
#           <div class="panel-title">المسار المستخدم</div>
#           <code style="font-size:0.7rem;">{spec['path']}</code>
#         </div>
#         """, unsafe_allow_html=True)

from pathlib import Path
import datetime
import re
import streamlit as st

from utils.detector import detect_dialect
from utils.indicators import classify_sarcasm_type, extract_indicators
from utils.predictor import TextClassifier, ModelLoadError

# ── APP_DIR = folder where app.py lives ──────────────────────────────────────
APP_DIR = Path(__file__).resolve().parent

# ── Model path resolution ─────────────────────────────────────────────────────


def resolve_model_dir(name: str) -> Path:
    candidates = [
        APP_DIR / "models" / name,
        APP_DIR / "models" / name / "output",
        APP_DIR.parent / name,
        APP_DIR.parent / name / "output",
    ]
    parent = APP_DIR
    for _ in range(4):
        parent = parent.parent
        candidates.append(parent / name)
        candidates.append(parent / name / "output")

    def has_artifacts(p: Path) -> bool:
        if not p.exists() or not p.is_dir():
            return False
        wanted = [
            "config.json", "tokenizer.json", "tokenizer_config.json",
            "model.safetensors", "pytorch_model.bin",
            "best_model.pt", "model.pt",
        ]
        for filename in wanted:
            if (p / filename).exists():
                return True
            if (p / "output" / filename).exists():
                return True
        try:
            return any(p.iterdir())
        except Exception:
            return False

    for candidate in candidates:
        if has_artifacts(candidate):
            return candidate

    return APP_DIR / "models" / name


# ── UPDATED MODEL SPECS ───────────────────────────────────────────────────────
MODEL_SPECS = {
    "fusha": {
        "name":        "MARBERTv2 — فصحى",
        "dialect_ar":  "العربية الفصحى",
        "path":        resolve_model_dir("fusha_model"),
        "short":       "فصحى",
        "description": "Modern Standard Arabic · MARBERTv2 + Asymmetric Focal Loss",
    },
    "darija": {
        "name":        "MARBERTv2 — دارجة (V1)",
        "dialect_ar":  "الدارجة المغربية",
        "path":        Path("/home/abdelileh-louhichi/Documents/sdia/Wanlp/sarcasm/darija_model1"),
        "short":       "دارجة",
        "description": "Maghrebi Darija · Intensity Option C (Scale 1-5)",
    },
}


TYPE_ICONS = {
    "polarity_contrast":   "⚡",
    "exaggeration":        "🔥",
    "rhetorical_question": "❓",
    "ironic_comparison":   "🔄",
}
TYPE_COLORS = {
    "polarity_contrast":   "#ef4444",
    "exaggeration":        "#f97316",
    "rhetorical_question": "#8b5cf6",
    "ironic_comparison":   "#3b82f6",
}

TYPE_LABELS_AR = {
    "polarity_contrast":   "تناقض قطبي",
    "exaggeration":        "مبالغة",
    "rhetorical_question": "سؤال بلاغي",
    "ironic_comparison":   "مقارنة ساخرة",
}

SARC_EMOJIS = {"😏", "😒", "🙄", "😂", "😭", "🤣", "💀", "☠️", "🙃"}
SARCASM_PHRASES = ["يا سلام على", "يا سلام"]
SARCASM_KEYWORD_PAIRS = [
    ("أكيد", "انتظار"),
    ("اكيد", "انتظار"),
    ("أكيد", "أحب"),
    ("اكيد", "احب"),
]
NON_SARCASM_PHRASES = [
    "أنا سعيد جدا اليوم",
    "انا سعيد جدا اليوم",
]
NEGATION_RE = re.compile(
    r"(?:^|\s)(لا|ليس|لم|لن|ما|مش|مو|ماشي)(?:\s|$)", re.UNICODE)
NON_SARCASM_SCORE = 0.2
SHOW_SARCASM_TYPE = True


@st.cache_resource(show_spinner=False)
def load_classifier(path_str: str) -> TextClassifier:
    return TextClassifier(Path(path_str))


# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="كاشف السخرية العربية",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@300;400;500;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {
    --bg:      #f0ede6;
    --surface: #e8e4dc;
    --card:    #1a1a1a;
    --border:  #d4cfc6;
    --text:    #1a1a1a;
    --muted:   #7a746c;
    --green:   #00c27a;
    --red:     #ff4444;
    --mono:    'IBM Plex Mono', monospace;
    --sans:    'Tajawal', sans-serif;
}

html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main, .block-container {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: var(--sans) !important;
    padding-top: 0 !important;
}
[data-testid="stSidebar"]  { display: none !important; }
#MainMenu, footer, header  { visibility: hidden; }
.block-container {
    padding: 0 2rem 3rem 2rem !important;
    max-width: 860px !important;
    margin: auto;
}

.topnav {
    display: flex; justify-content: space-between; align-items: center;
    padding: 1.1rem 0 1rem 0; border-bottom: 1px solid var(--border);
    margin-bottom: 1.4rem; direction: rtl;
}
.topnav-title  { font-size: 1.25rem; font-weight: 800; letter-spacing: -.4px; }
.topnav-sub    { font-family: var(--mono); font-size: .64rem; color: var(--muted); line-height: 1.6; text-align: left; }
.pill          { display: inline-flex; align-items: center; gap: .3rem; padding: .22rem .65rem; border-radius: 999px; font-size: .7rem; font-weight: 600; font-family: var(--mono); border: 1.5px solid currentColor; }
.pill-demo     { color: var(--green); }
.pill-model    { color: var(--muted); }

.chip-row      { display: flex; flex-wrap: wrap; gap: .45rem; justify-content: flex-end; margin-bottom: 1.1rem; direction: rtl; }
.chip          { background: #fff; border: 1px solid var(--border); border-radius: 999px; padding: .28rem .85rem; font-size: .82rem; color: var(--text); font-family: var(--sans); white-space: nowrap; }

/* Colored model selector radio buttons */
div[data-testid="stRadio"] label:first-of-type div[data-testid="stMarkdownContainer"] p {
    color: #7c3aed !important;
    font-weight: 700 !important;
}
div[data-testid="stRadio"] label:last-of-type div[data-testid="stMarkdownContainer"] p {
    color: #0369a1 !important;
    font-weight: 700 !important;
}
div[data-testid="stRadio"] label {
    border-radius: 999px !important;
    padding: .3rem .9rem !important;
    border: 1.5px solid var(--border) !important;
    background: #fff !important;
    transition: border-color .15s;
}
div[data-testid="stRadio"] label:first-of-type { border-color: #7c3aed !important; }
div[data-testid="stRadio"] label:last-of-type  { border-color: #0369a1 !important; }

.stButton > button {
    background: var(--card) !important; color: #f0ede6 !important;
    border: none !important; border-radius: 10px !important;
    font-family: var(--sans) !important; font-size: .95rem !important;
    font-weight: 700 !important; padding: .5rem 1.4rem !important;
}

textarea, .stTextArea textarea {
    background: var(--card) !important; color: #f0ede6 !important;
    border: none !important; border-radius: 0 0 12px 12px !important;
    font-family: var(--sans) !important; font-size: 1.05rem !important;
    direction: rtl !important; text-align: right !important;
}

.input-topbar {
    background: var(--card); border-radius: 12px 12px 0 0;
    padding: .85rem 1.4rem .3rem 1.4rem;
    display: flex; justify-content: space-between; direction: rtl;
}
.input-topbar span { font-family: var(--mono); font-size: .75rem; color: #888; }

.res-card {
    background: var(--card); border-radius: 16px;
    padding: 1.4rem 1.6rem; margin-bottom: .9rem;
    direction: rtl; position: relative; overflow: hidden; color: #fff;
}
.res-verdict   { font-size: 2rem; font-weight: 800; margin-bottom: .15rem; }
.res-verdict.s { color: var(--red); }
.res-verdict.n { color: var(--green); }
.res-big-icon  { position: absolute; left: 1.4rem; top: 50%; transform: translateY(-50%); font-size: 4.5rem; opacity: .12; }

.panel         { background: #fff; border: 1px solid var(--border); border-radius: 14px; padding: 1rem 1.25rem; margin-bottom: .9rem; direction: rtl; text-align: right; }
.panel-title   { font-family: var(--mono); font-size: .7rem; color: var(--muted); letter-spacing: .08em; text-transform: uppercase; margin-bottom: .7rem; }

.stats-grid    { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: .65rem; margin-bottom: .9rem; }
.stat-box      { background: #fff; border: 1px solid var(--border); border-radius: 12px; padding: .8rem 1rem; text-align: center; }
.stat-val      { font-size: 1.4rem; font-weight: 700; }
.stat-lbl      { font-size: .75rem; color: var(--muted); }

.dialect-badge {
    display: inline-flex; align-items: center; gap: .35rem;
    padding: .25rem .75rem; border-radius: 999px;
    font-size: .78rem; font-weight: 600; border: 1.5px solid; margin-bottom: .7rem;
}
.db-darija { border-color: #60a5fa; color: #1d4ed8; background: #eff6ff; }
.db-fusha  { border-color: #a78bfa; color: #6d28d9; background: #f5f3ff; }

/* Intensity Stars Styling */
.intensity-stars { color: #f97316; font-size: 1.4rem; letter-spacing: 2px; }

/* History rows */
.hist-row {
    display: flex; align-items: center; gap: .75rem;
    padding: .55rem 0; border-bottom: 1px solid var(--border);
    direction: rtl; font-size: .85rem;
}
.hist-row:last-child { border-bottom: none; }
.hist-badge { font-size: .7rem; font-family: var(--mono); padding: .15rem .5rem; border-radius: 999px; white-space: nowrap; }
.hist-s  { background: #fee2e2; color: #b91c1c; }
.hist-n  { background: #dcfce7; color: #15803d; }
.hist-text { flex: 1; text-align: right; color: var(--text); }
.hist-conf { font-family: var(--mono); font-size: .7rem; color: var(--muted); white-space: nowrap; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
for key, default in [("history", []), ("_stage", ""), ("model_key", "fusha")]:
    if key not in st.session_state:
        st.session_state[key] = default

if st.session_state._stage:
    st.session_state.input_text = st.session_state._stage
    st.session_state._stage = ""

# ── UI Header ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="topnav">
  <div style="display:flex;gap:.45rem;align-items:center;">
    <span class="pill pill-demo">● Option C Active</span>
    <span class="pill pill-model">darija_model1</span>
  </div>
  <div style="text-align:right">
    <div class="topnav-title">كاشف السخرية العربية</div>
    <div class="topnav-sub">ARABIC SARCASM DETECTION · SCALE 1-5 MODULE</div>
  </div>
</div>
""", unsafe_allow_html=True)


model_choice = st.radio(
    "model", options=["fusha", "darija"],
    format_func=lambda x: "📖 MSA" if x == "fusha" else "🗣️ Darija Model1",
    horizontal=True, label_visibility="collapsed"
)

# ── Input ─────────────────────────────────────────────────────────────────────
text = st.text_area("text_input", key="input_text", height=120,
                    placeholder="اكتب النص هنا...", label_visibility="collapsed")
col_a, col_c, _ = st.columns([2, 1, 5])
analyze = col_a.button("← تحليل", type="primary", use_container_width=True)
if col_c.button("مسح ×", use_container_width=True):
    st.session_state._stage = " "
    st.rerun()

# ── ANALYSIS LOGIC ────────────────────────────────────────────────────────────
if analyze:
    if not text.strip():
        st.warning("⚠️ يرجى إدخال نص.")
    else:
        spec = MODEL_SPECS[model_choice]
        emoji_hit = (model_choice == "fusha") and any(
            e in text for e in SARC_EMOJIS)
        sarcasm_hint = (model_choice == "fusha") and (
            any(p in text for p in SARCASM_PHRASES)
            or any(a in text and b in text for a, b in SARCASM_KEYWORD_PAIRS)
        )
        non_sarcasm_hint = (model_choice == "fusha") and any(
            p in text for p in NON_SARCASM_PHRASES)
        negation_hit = bool(NEGATION_RE.search(text))
        try:
            clf = load_classifier(str(spec["path"]))
            if model_choice == "fusha":
                clf.threshold = 0.65
            pred = clf.predict(text)
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

        is_s = pred.is_sarcastic
        conf = pred.confidence
        s_score = pred.sarcasm_score
        override_mode = None
        override_score = None
        if negation_hit or non_sarcasm_hint:
            override_mode = "non-sarcastic"
        elif emoji_hit:
            override_mode = "sarcastic"
            override_score = 0.6
        elif sarcasm_hint:
            override_mode = "sarcastic"
            override_score = 0.55

        if override_mode == "sarcastic":
            is_s = True
            s_score = max(s_score, override_score or s_score)
            conf = max(conf, s_score)
        elif override_mode == "non-sarcastic":
            is_s = False
            s_score = min(s_score, NON_SARCASM_SCORE)
            conf = max(conf, 1.0 - s_score)

        threshold_display = getattr(clf, "threshold", 0.5)
        if is_s:
            display_score = 0.5 + (s_score - threshold_display) / max(
                1e-6, 1.0 - threshold_display) * 0.5
        else:
            display_score = s_score / max(1e-6, threshold_display) * 0.5
        display_score = max(0.0, min(1.0, display_score))

        # Dialect Detection
        dialect = detect_dialect(text)
        db_cls = "db-darija" if dialect.label == "darija" else "db-fusha"
        st.markdown(
            f'<span class="dialect-badge {db_cls}">اللهجة: {dialect.label}</span>', unsafe_allow_html=True)

        # ── Main Result Card ──────────────────────────────────────────────────
        vc = "s" if is_s else "n"
        st.markdown(f"""
        <div class="res-card">
          <div class="res-verdict {vc}">{"نص ساخر 😏" if is_s else "نص عادي ✅"}</div>
          <div class="res-sub">اليقين: {conf*100:.0f}%</div>
        </div>
        """, unsafe_allow_html=True)

        type_en_hist = None
        type_ar_hist = None

        # ── FUSHA: Show Sarcasm Type ──────────────────────────────────────────
        if SHOW_SARCASM_TYPE and is_s and model_choice == "fusha":
            type_en = getattr(pred, "sarcasm_type", None) or (
                clf.sarcasm_type_en if hasattr(clf, "sarcasm_type_en") else None)
            type_ar = TYPE_LABELS_AR.get(type_en, type_en) if type_en else None
            type_conf = getattr(pred, "type_confidence", None) or (
                clf.type_confidence if hasattr(clf, "type_confidence") else None)

            if type_en:
                type_icon = TYPE_ICONS.get(type_en, "🔍")
                type_color = TYPE_COLORS.get(type_en, "#7c3aed")
                type_en_hist = type_en
                type_ar_hist = type_ar
                st.markdown(f"""
                <div class="panel" style="border-right: 5px solid {type_color};">
                  <div class="panel-title">نوع السخرية (Sarcasm Type)</div>
                  <div style="display:flex; align-items:center; gap:12px;">
                    <span style="font-size:1.6rem;">{type_icon}</span>
                    <span style="font-size:1.15rem; font-weight:800; color:{type_color};">{type_ar}</span>
                    <span style="font-family:var(--mono); font-size:.75rem; color:var(--muted);">{type_en}</span>
                    {f'<span style="font-family:var(--mono);font-size:.75rem;color:var(--muted);margin-right:auto;">{type_conf*100:.0f}%</span>' if type_conf else ''}
                  </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                heuristic_type = classify_sarcasm_type(
                    text, extract_indicators(text))
                type_ar = heuristic_type.label
                type_icon = heuristic_type.icon
                type_color = heuristic_type.color
                type_ar_hist = type_ar
                st.markdown(f"""
                <div class="panel" style="border-right: 5px solid {type_color};">
                  <div class="panel-title">نوع السخرية (Sarcasm Type)</div>
                  <div style="display:flex; align-items:center; gap:12px;">
                    <span style="font-size:1.6rem;">{type_icon}</span>
                    <span style="font-size:1.15rem; font-weight:800; color:{type_color};">{type_ar}</span>
                    <span style="font-family:var(--mono); font-size:.75rem; color:var(--muted);">تقديري</span>
                  </div>
                </div>
                """, unsafe_allow_html=True)

        # ── DARIJA: Option C Intensity ────────────────────────────────────────
        if is_s and model_choice == "darija":
            intensity = min(5, max(1, round(s_score * 5)))
            stars = "★" * intensity + "☆" * (5 - intensity)
            st.markdown(f"""
            <div class="panel" style="border-right: 5px solid #f97316;">
              <div class="panel-title">Option C: شدة السخرية (Intensity)</div>
              <div style="display:flex; align-items:center; gap:15px;">
                <span class="intensity-stars">{stars}</span>
                <span style="font-size:1.1rem; font-weight:800; color:var(--muted);">/ 5</span>
              </div>
              <div style="font-size:0.8rem; color:var(--muted); margin-top:5px;">
                مقياس حدة التهكم (من 1 إلى 5) بناءً على بيانات darija_model1
              </div>
            </div>
            """, unsafe_allow_html=True)

        # ── Stats ─────────────────────────────────────────────────────────────
            st.markdown(f"""
                <div class="stats-grid">
                    <div class="stat-box"><div class="stat-val">{display_score*100:.0f}%</div><div class="stat-lbl">ساخر</div></div>
                    <div class="stat-box"><div class="stat-val">{(1-display_score)*100:.0f}%</div><div class="stat-lbl">عادي</div></div>
                    <div class="stat-box"><div class="stat-val">{len(text.split())}</div><div class="stat-lbl">كلمات</div></div>
                </div>
                """, unsafe_allow_html=True)

        # ── Footer Panel ──────────────────────────────────────────────────────
        st.markdown(f"""
        <div class="panel">
          <div class="panel-title">المسار المستخدم</div>
          <code style="font-size:0.7rem;">{spec['path']}</code>
        </div>
        """, unsafe_allow_html=True)

        # ── Save to history ───────────────────────────────────────────────────
        st.session_state.history.insert(0, {
            "text":    text.strip(),
            "is_s":    is_s,
            "conf":    conf,
            "score":   s_score,
            "model":   model_choice,
            "type_en": type_en_hist,
            "type_ar": type_ar_hist or "",
            "time":    datetime.datetime.now().strftime("%H:%M"),
        })

# ── HISTORY PANEL ─────────────────────────────────────────────────────────────
if st.session_state.history:
    st.markdown("""
    <div class="panel">
      <div class="panel-title">السجل · HISTORY</div>
    """, unsafe_allow_html=True)

    rows_html = ""
    for item in st.session_state.history:
        badge_cls = "hist-s" if item["is_s"] else "hist-n"
        badge_txt = "ساخر 😏" if item["is_s"] else "عادي ✅"
        model_lbl = "MSA" if item["model"] == "fusha" else "Darija"
        type_part = f' · <span style="color:#7c3aed;font-size:.7rem;">{item["type_ar"]}</span>' if item.get(
            "type_ar") else ""
        rows_html += f"""
        <div class="hist-row">
          <span class="hist-conf">{item['time']}</span>
          <span class="hist-badge" style="background:#f3f4f6;color:#374151;">{model_lbl}</span>
          <span class="hist-badge {badge_cls}">{badge_txt}</span>
          <span class="hist-conf">{item['conf']*100:.0f}%</span>
          <span class="hist-text">{item['text'][:80]}{'…' if len(item['text']) > 80 else ''}{type_part}</span>
        </div>
        """

    st.markdown(rows_html + "</div>", unsafe_allow_html=True)

    if st.button("مسح السجل 🗑️"):
        st.session_state.history = []
        st.rerun()
