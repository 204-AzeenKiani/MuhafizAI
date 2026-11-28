import hashlib
import io
import time
from datetime import datetime, timezone
from PIL import Image
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="MuhafizAI — Cyber Harassment Evidence & Legal Support Agent",
    page_icon="🛡️",
    layout="wide",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', 'Noto Nastaliq Urdu', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        .stApp {
            background: radial-gradient(circle at top left, #fdf4ff 0%, #f8fafc 42%, #eff6ff 100%);
        }

        .hero-card {
            background: linear-gradient(120deg, #ffffff 0%, #fdf2f8 52%, #eff6ff 100%);
            border: 1px solid rgba(148, 163, 184, 0.28);
            border-radius: 18px;
            padding: 22px 26px;
            margin-bottom: 14px;
            box-shadow: 0 10px 25px -12px rgba(15, 23, 42, 0.10);
        }

        .hero-badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 10px;
        }

        .hero-badge {
            display: inline-block;
            background-color: rgba(255, 255, 255, 0.85);
            border: 1px solid #e2e8f0;
            color: #334155;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 4px 11px;
            border-radius: 999px;
        }

        .empower-box {
            background: linear-gradient(90deg, #f0fdf4 0%, #ecfdf5 100%);
            border: 1px solid #bbf7d0;
            border-left: 5px solid #16a34a;
            border-radius: 14px;
            padding: 14px 18px;
            margin-bottom: 16px;
            color: #14532d;
            box-shadow: 0 4px 14px -8px rgba(22, 163, 74, 0.25);
        }

        .precaution-box {
            background: #fffbeb;
            border: 1px solid #fde68a;
            border-left: 5px solid #d97706;
            border-radius: 12px;
            padding: 12px 16px;
            margin-top: 10px;
            color: #78350f;
            font-size: 0.92rem;
            line-height: 1.65;
        }

        .nav-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 18px 18px 14px 18px;
            margin-bottom: 10px;
            box-shadow: 0 6px 18px -10px rgba(15, 23, 42, 0.08);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }

        .nav-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 24px -12px rgba(15, 23, 42, 0.14);
        }

        .nav-card h4 {
            margin-top: 0;
            margin-bottom: 8px;
            color: #0f172a;
            font-weight: 700;
        }

        .helpline-pill {
            display: inline-block;
            background: #f1f5f9;
            color: #0f172a;
            font-weight: 700;
            font-size: 0.84rem;
            padding: 3px 9px;
            border-radius: 8px;
            border: 1px solid #cbd5e1;
        }

        .small-muted {
            color: #475569;
            font-size: 0.93rem;
            line-height: 1.6;
        }

        div[data-testid="stExpander"] {
            background-color: rgba(255, 255, 255, 0.78);
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            box-shadow: 0 6px 18px -12px rgba(15, 23, 42, 0.08);
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #db2777 0%, #4f46e5 100%);
            border: none;
            border-radius: 12px;
            padding: 0.65rem 1rem;
            font-weight: 600;
            box-shadow: 0 8px 18px -8px rgba(79, 70, 229, 0.45);
        }

        .stButton > button:not([kind="primary"]) {
            border-radius: 11px;
            border: 1px solid #cbd5e1;
            background-color: #ffffff;
            color: #1e293b;
            font-weight: 500;
        }

        .stButton > button:not([kind="primary"]):hover {
            border-color: #94a3b8;
            background-color: #f8fafc;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

for key, default in [
    ("analysis_result", None),
    ("used_model_name", None),
    ("evidence_records", []),
    ("context_summary", ""),
    ("follow_up_history", []),
    ("pending_question", ""),
]:
    if key not in st.session_state:
        st.session_state[key] = default

UI_STRINGS = {
    "Roman Urdu": {
        "sidebar_header": "🔐 Agent Setup",
        "lang_label": "Screen & Guidance Language (Zubaan)",
        "test_btn": "⚡ Test API Connection",
        "no_key_err": "Pehle API key paste karein.",
        "testing_spinner": "Testing connection...",
        "connected_msg": "Connected ({model}): {reply}",
        "conn_fail_msg": "Connection test failed: {err}",
        "helplines_header": "📞 Direct Helplines (PK)",
        "nccia_label": "NCCIA Cyber Crime:",
        "drf_label": "DRF Cyber Harassment:",
        "police_label": "Emergency Police:",
        "open_nccia_btn": "🌐 Open NCCIA Complaint Portal",
        "reset_btn": "🔄 Reset Session",
        "badge_peca": "⚖️ PECA Sec. 20, 21, 24",
        "badge_hash": "🔒 SHA-256 Evidence Log",
        "badge_pk": "🇵🇰 NCCIA & DRF Support",
        "subtitle": "Cyber Harassment Evidence Documentation, PECA Guidance & Complaint Navigation Agent • GDG Live Pakistan DevFest Buildathon 2026",
        "empower_strong": "💚 Aap akeli nahi hain.",
        "empower_rest": "Online harassment ke waqt khud ko safe rakhna, saboot mehfooz karna, aur apni awaz uthana aap ka haq hai.",
        "nav_expander": "🧭 Where & How to File Your Complaint (Easy Step-by-Step Navigation)",
        "nav1_title": "1️⃣ NCCIA Online Portal",
        "nav1_desc": "Pakistan ki official cyber crime authority (NCCIA) par online complaint darj karein. Apna naam, CNIC, phone, aur MuhafizAI ka draft paste karein.",
        "nav1_btn": "🚀 Go to NCCIA Portal (complaint.nccia.gov.pk)",
        "nav2_title": "2️⃣ Call NCCIA Helpline",
        "nav2_desc": "Agar online form bharna mushkil lage toh <strong>1799</strong> par call karein—representative aap ko complaint registration mein guide karega.",
        "nav2_btn": "🌐 Visit NCCIA Official Website (nccia.gov.pk)",
        "nav3_title": "3️⃣ Free Confidential Support",
        "nav3_desc": "Digital Rights Foundation (DRF) ki toll-free helpline <strong>0800-39393</strong> par free legal, digital safety aur emotional guidance hasil karein.",
        "nav3_btn": "🤝 Digital Rights Foundation Helpline Info",
        "precaution_strong": "⚠️ Choti Si Ehtiyat (Submission Precaution):",
        "precaution_rest": "Summary ya draft submit karte waqt apni <strong>passwords, OTPs, ya bank card ke full numbers</strong> form mein na likhein—sirf waqiat ki sachchi details, dates/times, account links/usernames, aur zaroori contact/CNIC info dein.",
        "sec1_header": "1. Evidence & Incident",
        "upload_label": "Upload screenshots (PNG, JPG, WEBP)",
        "incident_label": "What happened? (English, Roman Urdu, or Urdu)",
        "incident_placeholder": "Describe harassment, account details, dates, or threats...",
        "analyze_btn": "⚡ Analyze & Draft",
        "sec2_header": "2. Analysis & NCCIA Draft",
        "missing_input_warn": "Kam az kam ek screenshot upload karein ya incident likhein.",
        "analyzing_spinner": "Analyzing evidence and drafting complaint...",
        "default_incident_prompt": "Analyze uploaded screenshot(s).",
        "offline_warning": "Live AI unavailable ({err}). Using offline fallback draft so you can still proceed.",
        "no_key_offline_info": "API key enter nahi ki gayi—offline fallback draft tayyar kiya gaya hai.",
        "offline_model_label": "Offline Fallback Template",
        "generated_using": "Generated using: {model}",
        "download_btn": "⬇️ Download Report (.txt)",
        "proceed_nccia_btn": "🚀 Proceed to NCCIA Portal",
        "idle_info": "Evidence ya incident details de kar **Analyze & Draft** dabayein.",
        "sec3_header": "3. Follow-Up Questions",
        "q_formal_btn": "✍️ Make draft more formal",
        "q_formal_prompt": "Make the NCCIA complaint draft concise and formal with clear placeholders.",
        "q_steps_btn": "🗣️ Step-by-step filing guide",
        "q_steps_prompt": "Explain in very simple Roman Urdu how to fill the NCCIA online form or call 1799.",
        "q_safety_btn": "🛡️ Urgent safety tips",
        "q_safety_prompt": "What immediate safety steps should I take right now?",
        "followup_input_label": "Ask a follow-up question",
        "followup_placeholder": "Ask about PECA, evidence, complaint wording, or how to file...",
        "send_followup_btn": "💬 Send Follow-Up",
        "no_key_followup_err": "Gemini API Key enter karein.",
        "empty_q_warn": "Sawal likhein.",
        "followup_spinner": "Generating follow-up response...",
        "followup_err": "Follow-up error: {err}",
    },
    "English": {
        "sidebar_header": "🔐 Agent Setup",
        "lang_label": "Screen & Guidance Language",
        "test_btn": "⚡ Test API Connection",
        "no_key_err": "Please paste your Gemini API key first.",
        "testing_spinner": "Testing connection...",
        "connected_msg": "Connected ({model}): {reply}",
        "conn_fail_msg": "Connection test failed: {err}",
        "helplines_header": "📞 Direct Helplines (PK)",
        "nccia_label": "NCCIA Cyber Crime:",
        "drf_label": "DRF Cyber Harassment:",
        "police_label": "Emergency Police:",
        "open_nccia_btn": "🌐 Open NCCIA Complaint Portal",
        "reset_btn": "🔄 Reset Session",
        "badge_peca": "⚖️ PECA Sec. 20, 21, 24",
        "badge_hash": "🔒 SHA-256 Evidence Log",
        "badge_pk": "🇵🇰 NCCIA & DRF Support",
        "subtitle": "Cyber Harassment Evidence Documentation, PECA Guidance & Complaint Navigation Agent • GDG Live Pakistan DevFest Buildathon 2026",
        "empower_strong": "💚 You are not alone.",
        "empower_rest": "Protecting yourself during online harassment, preserving evidence, and speaking up is your right.",
        "nav_expander": "🧭 Where & How to File Your Complaint (Easy Step-by-Step Navigation)",
        "nav1_title": "1️⃣ NCCIA Online Portal",
        "nav1_desc": "File an online complaint with Pakistan's official cyber crime authority (NCCIA). Fill in your name, CNIC, phone, and paste your MuhafizAI draft.",
        "nav1_btn": "🚀 Go to NCCIA Portal (complaint.nccia.gov.pk)",
        "nav2_title": "2️⃣ Call NCCIA Helpline",
        "nav2_desc": "If filling the online form feels difficult, call <strong>1799</strong>—a representative will guide you through complaint registration.",
        "nav2_btn": "🌐 Visit NCCIA Official Website (nccia.gov.pk)",
        "nav3_title": "3️⃣ Free Confidential Support",
        "nav3_desc": "Reach Digital Rights Foundation (DRF) on toll-free <strong>0800-39393</strong> for free legal, digital safety, and emotional guidance.",
        "nav3_btn": "🤝 Digital Rights Foundation Helpline Info",
        "precaution_strong": "⚠️ Important Submission Precaution:",
        "precaution_rest": "Do not enter <strong>passwords, OTPs, or full bank card numbers</strong> when submitting a summary or draft—include only truthful incident details, dates/times, account links/usernames, and required contact/CNIC information.",
        "sec1_header": "1. Evidence & Incident",
        "upload_label": "Upload screenshots (PNG, JPG, WEBP)",
        "incident_label": "What happened? (English, Roman Urdu, or Urdu)",
        "incident_placeholder": "Describe harassment, account details, dates, or threats...",
        "analyze_btn": "⚡ Analyze & Draft",
        "sec2_header": "2. Analysis & NCCIA Draft",
        "missing_input_warn": "Please upload at least one screenshot or describe the incident.",
        "analyzing_spinner": "Analyzing evidence and drafting complaint...",
        "default_incident_prompt": "Analyze uploaded screenshot(s).",
        "offline_warning": "Live AI unavailable ({err}). Using offline fallback draft so you can still proceed.",
        "no_key_offline_info": "No API key entered—an offline fallback draft has been prepared.",
        "offline_model_label": "Offline Fallback Template",
        "generated_using": "Generated using: {model}",
        "download_btn": "⬇️ Download Report (.txt)",
        "proceed_nccia_btn": "🚀 Proceed to NCCIA Portal",
        "idle_info": "Provide evidence or incident details and click **Analyze & Draft**.",
        "sec3_header": "3. Follow-Up Questions",
        "q_formal_btn": "✍️ Make draft more formal",
        "q_formal_prompt": "Make the NCCIA complaint draft concise and formal with clear placeholders.",
        "q_steps_btn": "🗣️ Step-by-step filing guide",
        "q_steps_prompt": "Explain in clear, simple steps how to fill the NCCIA online form or call 1799.",
        "q_safety_btn": "🛡️ Urgent safety tips",
        "q_safety_prompt": "What immediate safety steps should I take right now?",
        "followup_input_label": "Ask a follow-up question",
        "followup_placeholder": "Ask about PECA, evidence, complaint wording, or how to file...",
        "send_followup_btn": "💬 Send Follow-Up",
        "no_key_followup_err": "Please enter your Gemini API key.",
        "empty_q_warn": "Please enter a question.",
        "followup_spinner": "Generating follow-up response...",
        "followup_err": "Follow-up error: {err}",
    },
    "Urdu (اردو)": {
        "sidebar_header": "🔐 ایجنٹ سیٹ اپ",
        "lang_label": "اسکرین اور رہنمائی کی زبان",
        "test_btn": "⚡ اے پی آئی کنکشن چیک کریں",
        "no_key_err": "براہ کرم پہلے Gemini API کی پیسٹ کریں۔",
        "testing_spinner": "کنکشن چیک کیا جا رہا ہے...",
        "connected_msg": "منسلک ({model}): {reply}",
        "conn_fail_msg": "کنکشن ناکام رہا: {err}",
        "helplines_header": "📞 براہِ راست ہیلپ لائنز (پاکستان)",
        "nccia_label": "این سی سی آئی اے سائبر کرائم:",
        "drf_label": "ڈی آر ایف ہراسیت ہیلپ لائن:",
        "police_label": "ایمرجنسی پولیس:",
        "open_nccia_btn": "🌐 این سی سی آئی اے پورٹل کھولیں",
        "reset_btn": "🔄 سیشن ری سیٹ کریں",
        "badge_peca": "⚖️ پیکا سیکشن 20، 21، 24",
        "badge_hash": "🔒 SHA-256 شواہد لاگ",
        "badge_pk": "🇵🇰 این سی سی آئی اے اور ڈی آر ایف سپورٹ",
        "subtitle": "آن لائن ہراسیت کے شواہد کی دستاویز سازی، پیکا رہنمائی اور شکایت نیویگیشن ایجنٹ • GDG Live Pakistan DevFest Buildathon 2026",
        "empower_strong": "💚 آپ اکیلی نہیں ہیں۔",
        "empower_rest": "آن لائن ہراسیت کے وقت خود کو محفوظ رکھنا، شواہد سنبھالنا اور آواز اٹھانا آپ کا حق ہے۔",
        "nav_expander": "🧭 شکایت کہاں اور کیسے درج کروائیں؟ (آسان مرحلہ وار رہنمائی)",
        "nav1_title": "1️⃣ این سی سی آئی اے آن لائن پورٹل",
        "nav1_desc": "پاکستان کے سرکاری سائبر کرائم ادارے (NCCIA) کے پورٹل پر آن لائن شکایت درج کریں۔ اپنا نام، شناختی کارڈ نمبر، فون اور محافظ اے آئی کا ڈرافٹ درج کریں۔",
        "nav1_btn": "🚀 این سی سی آئی اے پورٹل پر جائیں (complaint.nccia.gov.pk)",
        "nav2_title": "2️⃣ این سی سی آئی اے ہیلپ لائن پر کال کریں",
        "nav2_desc": "اگر آن لائن فارم بھرنا مشکل لگے تو <strong>1799</strong> پر کال کریں—نمائندہ شکایت درج کروانے میں آپ کی رہنمائی کرے گا۔",
        "nav2_btn": "🌐 این سی سی آئی اے کی سرکاری ویب سائٹ دیکھیں (nccia.gov.pk)",
        "nav3_title": "3️⃣ مفت اور خفیہ مدد (ڈی آر ایف)",
        "nav3_desc": "ڈیجیٹل رائٹس فاؤنڈیشن (DRF) کی ٹول فری ہیلپ لائن <strong>0800-39393</strong> پر مفت قانونی، ڈیجیٹل سیفٹی اور جذباتی رہنمائی حاصل کریں۔",
        "nav3_btn": "🤝 ڈیجیٹل رائٹس فاؤنڈیشن ہیلپ لائن معلومات",
        "precaution_strong": "⚠️ ایک ضروری احتیاط (درخواست جمع کرواتے وقت):",
        "precaution_rest": "خلاصہ یا ڈرافٹ جمع کرواتے وقت اپنے <strong>پاس ورڈز، او ٹی پی (OTPs) یا بینک کارڈ کے مکمل نمبرز</strong> فارم میں نہ لکھیں—صرف واقعے کی درست تفصیلات، تاریخ/وقت، اکاؤنٹ لنکس/یوزر نیمز اور ضروری رابطہ/شناختی معلومات دیں۔",
        "sec1_header": "1. شواہد اور واقعے کی تفصیل",
        "upload_label": "اسکرین شاٹس اپ لوڈ کریں (PNG, JPG, WEBP)",
        "incident_label": "کیا واقعہ پیش آیا؟ (انگریزی، رومن اردو یا اردو)",
        "incident_placeholder": "ہراسیت، اکاؤنٹ کی تفصیل، تاریخ یا دھمکیوں کی وضاحت لکھیں...",
        "analyze_btn": "⚡ تجزیہ اور ڈرافٹ تیار کریں",
        "sec2_header": "2. تجزیہ اور این سی سی آئی اے ڈرافٹ",
        "missing_input_warn": "کم از کم ایک اسکرین شاٹ اپ لوڈ کریں یا واقعے کی تفصیل لکھیں۔",
        "analyzing_spinner": "شواہد کا تجزیہ اور شکایت کا ڈرافٹ تیار کیا جا رہا ہے...",
        "default_incident_prompt": "اپ لوڈ شدہ اسکرین شاٹس کا تجزیہ کریں۔",
        "offline_warning": "لائیو اے آئی دستیاب نہیں ({err})۔ آپ کی سہولت کے لیے آف لائن ڈرافٹ تیار کیا گیا ہے۔",
        "no_key_offline_info": "API کی درج نہیں کی گئی—آف لائن ڈرافٹ تیار کیا گیا ہے۔",
        "offline_model_label": "آف لائن فال بیک ٹیمپلیٹ",
        "generated_using": "تیار کردہ ذریعہ: {model}",
        "download_btn": "⬇️ رپورٹ ڈاؤن لوڈ کریں (.txt)",
        "proceed_nccia_btn": "🚀 این سی سی آئی اے پورٹل پر جائیں",
        "idle_info": "شواہد یا واقعے کی تفصیل دے کر **تجزیہ اور ڈرافٹ تیار کریں** پر کلک کریں۔",
        "sec3_header": "3. مزید سوالات",
        "q_formal_btn": "✍️ ڈرافٹ کو مزید رسمی بنائیں",
        "q_formal_prompt": "Make the NCCIA complaint draft concise and formal with clear placeholders.",
        "q_steps_btn": "🗣️ شکایت درج کروانے کے آسان مراحل",
        "q_steps_prompt": "Explain in clear, simple Urdu how to fill the NCCIA online form or call 1799.",
        "q_safety_btn": "🛡️ فوری حفاظتی اقدامات",
        "q_safety_prompt": "What immediate safety steps should I take right now?",
        "followup_input_label": "مزید سوال پوچھیں",
        "followup_placeholder": "پیکا، شواہد، شکایت کی عبارت یا طریقہ کار کے بارے میں پوچھیں...",
        "send_followup_btn": "💬 سوال بھیجیں",
        "no_key_followup_err": "براہ کرم Gemini API کی درج کریں۔",
        "empty_q_warn": "براہ کرم سوال لکھیں۔",
        "followup_spinner": "جواب تیار کیا جا رہا ہے...",
        "followup_err": "فالو اپ خرابی: {err}",
    },
}

PRIMARY_MODEL = "gemini-3.8-flash"

SYSTEM_INSTRUCTION = """
You are MuhafizAI, a compassionate, accurate digital safety and PECA documentation assistant for women in Pakistan.
Be supportive, empowering, clear, and concise—use simple bullet points so even non-technical users can understand easily.
Note briefly that this is AI documentation support, not formal legal representation.

Use these exact headings for primary analysis:
## 1. Supportive Summary
## 2. PECA Relevance (Sections 20, 21, 24)
## 3. Immediate Safety & Evidence Steps
## 4. NCCIA / DRF Draft Complaint
## 5. Follow-Up Questions (3 short prompts)
"""


def compute_sha256(file_bytes: bytes) -> str:
    return hashlib.sha256(file_bytes).hexdigest()


def optimize_image_for_ai(raw_bytes: bytes, max_side: int = 800) -> tuple[bytes, str]:
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img = img.convert("RGB")
        img.thumbnail((max_side, max_side))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=75, optimize=True)
        return buf.getvalue(), "image/jpeg"
    except Exception:
        return raw_bytes, "image/png"


def build_offline_fallback_report(incident: str, records: list[dict], lang: str = "Roman Urdu") -> str:
    clean_incident = incident.strip() or "Screenshot evidence uploaded by user for documentation."
    if records:
        files_block = "\n".join(
            [f"- {r['File']} | SHA-256: {r['SHA-256']} | Logged: {r['UTC Time']}" for r in records]
        )
    else:
        files_block = "- No screenshot files attached yet."

    if lang == "Urdu (اردو)":
        return f"""## 1. Supportive Summary / حمایتی خلاصہ
- آپ اکیلی نہیں ہیں—آپ کے واقعے اور شواہد کا ابتدائی ریکارڈ محفوظ کر لیا گیا ہے۔
- *نوٹ: لائیو اے آئی ماڈل فی الحال مصروف یا دستیاب نہیں ہے، اس لیے یہ آف لائن ڈرافٹ تیار کیا گیا ہے (صرف دستاویز سازی کی معاونت، باضابطہ قانونی نمائندگی نہیں)۔*

## 2. PECA Relevance (Sections 20, 21, 24)
- **سیکشن 20:** آن لائن ہتکِ عزت، شہرت کو نقصان یا دھمکی/ہراسیت سے متعلق معاملات میں دیکھا جاتا ہے۔
- **سیکشن 21:** رضامندی کے بغیر تصویر/ویڈیو یا نجی/ہراساں کرنے والے مواد کے غلط استعمال سے متعلق ہو سکتا ہے۔
- **سیکشن 24:** سائبر اسٹاکنگ یا آن لائن ہراسیت کے حوالے سے متعلق ہو سکتا ہے۔

## 3. Immediate Safety & Evidence Steps / فوری حفاظت اور شواہد
- اصل اسکرین شاٹس، پروفائل لنکس، یوزر نیمز اور تاریخ/وقت محفوظ رکھیں، ڈیلیٹ نہ کریں۔
- اکاؤنٹس پر مضبوط پاس ورڈ اور ٹو فیکٹر آتھنٹیکیشن (2FA) فعال رکھیں۔
- ضرورت پڑنے پر کسی قابلِ اعتماد فرد، این سی سی آئی اے ہیلپ لائن (**1799**) یا ڈی آر ایف (**0800-39393**) سے مدد لیں۔

## 4. NCCIA / DRF Draft Complaint / درخواست کا مسودہ
To,
The Officer In-Charge,
National Cyber Crime Investigation Agency (NCCIA), Pakistan.

Subject: Complaint Regarding Online Harassment / Cyber Misconduct

Respected Sir/Madam,
I, [Your Full Name], holding CNIC [Your 13-Digit CNIC], contact number [Your Phone Number], am submitting this complaint regarding online harassment/misconduct experienced by me.

Incident Details:
{clean_incident}

Evidence Log (SHA-256 Integrity Record):
{files_block}

I kindly request NCCIA to register my complaint, preserve digital evidence, and guide me on the next legal steps.

Yours sincerely,
[Your Full Name]
[Date]

## 5. Follow-Up Questions (3 short prompts)
- میں این سی سی آئی اے پورٹل پر آن لائن فارم کیسے بھر سکتی ہوں؟
- کال کرنے پر 1799 یا 0800-39393 پر کیا تفصیلات بتانی چاہئیں؟
- شواہد کو ضائع ہونے سے بچانے کے لیے کیا احتیاط کروں؟
"""

    if lang == "English":
        return f"""## 1. Supportive Summary
- You are not alone—your incident details and evidence log have been recorded.
- *Note: Live AI is currently unavailable or busy, so this structured offline fallback draft has been generated (AI documentation support only, not formal legal representation).*

## 2. PECA Relevance (Sections 20, 21, 24)
- **Section 20:** Often relevant to online defamation, harm to reputation, or threatening/harassing statements.
- **Section 21:** May apply to non-consensual sharing or misuse of images/videos or harassing private material.
- **Section 24:** May apply to cyber stalking or repeated online harassment.

## 3. Immediate Safety & Evidence Steps
- Keep original screenshots, screen recordings, profile URLs, usernames/IDs, and timestamps intact.
- Enable strong passwords and Two-Factor Authentication (2FA) on your accounts.
- Reach out to a trusted person, NCCIA helpline (**1799**), or DRF (**0800-39393**) for support.

## 4. NCCIA / DRF Draft Complaint
To,
The Officer In-Charge,
National Cyber Crime Investigation Agency (NCCIA), Pakistan.

Subject: Complaint Regarding Online Harassment / Cyber Misconduct

Respected Sir/Madam,
I, [Your Full Name], holding CNIC [Your 13-Digit CNIC], contact number [Your Phone Number], am submitting this complaint regarding online harassment/misconduct experienced by me.

Incident Details:
{clean_incident}

Evidence Log (SHA-256 Integrity Record):
{files_block}

I kindly request NCCIA to register my complaint, preserve digital evidence, and guide me on the next legal steps.

Yours sincerely,
[Your Full Name]
[Date]

## 5. Follow-Up Questions (3 short prompts)
- How do I fill out the NCCIA portal form step by step?
- What should I share when calling 1799 or 0800-39393?
- How do I keep my digital evidence safe from loss?
"""

    return f"""## 1. Supportive Summary
- Aap akeli nahi hain—aap ke waqiat aur saboot ka initial record mehfooz kar liya gaya hai.
- *Note: Live AI model filhaal unavailable/busy hai, is liye yeh structured offline fallback draft tayyar kiya gaya hai (AI documentation support only, not formal legal representation).*

## 2. PECA Relevance (Sections 20, 21, 24)
- **Section 20:** Online defamation, izzat/reputation ko nuqsan, ya dhamki/harassment se mutalliq waqiat ke liye dekha jata hai.
- **Section 21:** Kisi shakhs ki consent ke baghair us ki tasveer/video ya private/harassing material ke misuse ya online share karne se mutalliq ho sakta hai.
- **Section 24:** Cyber stalking ya online harassment ke silsile mein relevant ho sakta hai.

## 3. Immediate Safety & Evidence Steps
- Original screenshots, screen recordings, profile links, usernames/IDs, aur dates/times delete na karein.
- Apne accounts par Strong Password aur Two-Factor Authentication (2FA) on rakhein.
- Zaroori ho toh kisi bharosemand family member, NCCIA helpline (**1799**), ya DRF (**0800-39393**) se madad lein.

## 4. NCCIA / DRF Draft Complaint
To,
The Officer In-Charge,
National Cyber Crime Investigation Agency (NCCIA), Pakistan.

Subject: Complaint Regarding Online Harassment / Cyber Misconduct

Respected Sir/Madam,
I, [Your Full Name], holding CNIC [Your 13-Digit CNIC], contact number [Your Phone Number], am submitting this complaint regarding online harassment/misconduct experienced by me.

Incident Details:
{clean_incident}

Evidence Log (SHA-256 Integrity Record):
{files_block}

I kindly request NCCIA to register my complaint, preserve digital evidence, and guide me on the next legal steps.

Yours sincerely,
[Your Full Name]
[Date]

## 5. Follow-Up Questions (3 short prompts)
- Main NCCIA portal (`complaint.nccia.gov.pk`) par form kaise bharoon?
- Agar mujhe call karni ho toh **1799** ya **0800-39393** par kya batana chahiye?
- Saboot ko delete hone se bachane ke liye kya ahtiyat karoon?
"""


@st.cache_resource
def get_client(api_key: str) -> genai.Client:
    return genai.Client(
        api_key=api_key.strip(),
        http_options=types.HttpOptions(timeout=90000),
    )


def discover_flash_models(api_key: str) -> list[str]:
    models_order = [PRIMARY_MODEL]
    try:
        client = get_client(api_key)
        for m in client.models.list():
            name = getattr(m, "name", "") or ""
            clean_name = name.replace("models/", "")
            supported = getattr(m, "supported_actions", None) or getattr(m, "supported_generation_methods", None) or []
            if "gemini" in clean_name.lower() and "flash" in clean_name.lower():
                if not supported or "generateContent" in supported or "generate_content" in supported:
                    if clean_name not in models_order:
                        models_order.append(clean_name)
    except Exception:
        pass
    return models_order


def is_transient_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(
        token in msg
        for token in [
            "503",
            "unavailable",
            "429",
            "resource_exhausted",
            "504",
            "deadline_exceeded",
            "timed out",
            "timeout",
        ]
    )


def is_not_found_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "404" in msg or "not_found" in msg or "not found" in msg


def generate_with_fallback(
    api_key: str,
    contents,
    config: types.GenerateContentConfig,
    retries_per_model: int = 2,
    base_delay: float = 1.2,
):
    client = get_client(api_key)
    candidate_models = [PRIMARY_MODEL]
    discovered = False
    last_err = None

    idx = 0
    while idx < len(candidate_models):
        model_name = candidate_models[idx]
        for attempt in range(retries_per_model):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )
                return resp, model_name
            except Exception as exc:
                last_err = exc
                if is_not_found_error(exc) or is_transient_error(exc):
                    if not discovered:
                        candidate_models = discover_flash_models(api_key)
                        discovered = True
                if is_not_found_error(exc):
                    break
                if is_transient_error(exc) and attempt < retries_per_model - 1:
                    time.sleep(base_delay * (attempt + 1))
                    continue
                if is_transient_error(exc):
                    break
                raise
        idx += 1
    raise last_err


# --- Sidebar ---
with st.sidebar:
    selected_lang = st.selectbox(
        "🌐 Language / Zubaan / زبان",
        ["Roman Urdu", "English", "Urdu (اردو)"],
    )
    t = UI_STRINGS[selected_lang]

    st.header(t["sidebar_header"])
    default_key = st.secrets.get("GEMINI_API_KEY", "") if "GEMINI_API_KEY" in st.secrets else ""
    user_api_key = st.text_input("Gemini API Key (Optional)", type="password", placeholder="AIza...")
    api_key = user_api_key.strip() or default_key

    if st.button(t["test_btn"], use_container_width=True):
        if not api_key.strip():
            st.error(t["no_key_err"])
        else:
            try:
                with st.spinner(t["testing_spinner"]):
                    r, used_model = generate_with_fallback(
                        api_key=api_key,
                        contents="Say Ready",
                        config=types.GenerateContentConfig(max_output_tokens=10),
                        retries_per_model=2,
                        base_delay=1.0,
                    )
                st.success(t["connected_msg"].format(model=used_model, reply=r.text.strip()))
            except Exception as e:
                st.error(t["conn_fail_msg"].format(err=e))

    st.divider()
    st.subheader(t["helplines_header"])
    st.markdown(
        f"""
        - **{t["nccia_label"]}** <span class="helpline-pill">1799</span> (24/7)
        - **{t["drf_label"]}** <span class="helpline-pill">0800-39393</span>
        - **{t["police_label"]}** <span class="helpline-pill">15</span>
        """,
        unsafe_allow_html=True,
    )
    st.link_button(
        t["open_nccia_btn"],
        "https://complaint.nccia.gov.pk",
        use_container_width=True,
    )

    st.divider()
    if st.button(t["reset_btn"], use_container_width=True):
        st.session_state.analysis_result = None
        st.session_state.used_model_name = None
        st.session_state.evidence_records = []
        st.session_state.context_summary = ""
        st.session_state.follow_up_history = []
        st.session_state.pending_question = ""
        st.rerun()

# --- Header & Empowerment ---
st.markdown(
    f"""
    <div class="hero-card">
        <div class="hero-badge-row">
            <span class="hero-badge">🛡️ MuhafizAI</span>
            <span class="hero-badge">{t["badge_peca"]}</span>
            <span class="hero-badge">{t["badge_hash"]}</span>
            <span class="hero-badge">{t["badge_pk"]}</span>
        </div>
        <h1 style="margin: 2px 0 6px 0; color: #0f172a; font-weight: 700;">MuhafizAI</h1>
        <p style="margin-bottom: 0;" class="small-muted">
            {t["subtitle"]}
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="empower-box">
        <strong>{t["empower_strong"]}</strong> {t["empower_rest"]}
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Direct Authority Navigation Section (Easy for Non-Tech Users) ---
with st.expander(t["nav_expander"], expanded=True):
    n1, n2, n3 = st.columns(3)
    with n1:
        st.markdown(
            f"""
            <div class="nav-card">
                <h4>{t["nav1_title"]}</h4>
                <p class="small-muted">
                {t["nav1_desc"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.link_button(
            t["nav1_btn"],
            "https://complaint.nccia.gov.pk",
            use_container_width=True,
        )
    with n2:
        st.markdown(
            f"""
            <div class="nav-card">
                <h4>{t["nav2_title"]} (<span class="helpline-pill">1799</span>)</h4>
                <p class="small-muted">
                {t["nav2_desc"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.link_button(
            t["nav2_btn"],
            "https://www.nccia.gov.pk",
            use_container_width=True,
        )
    with n3:
        st.markdown(
            f"""
            <div class="nav-card">
                <h4>{t["nav3_title"]} (<span class="helpline-pill">0800-39393</span>)</h4>
                <p class="small-muted">
                {t["nav3_desc"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.link_button(
            t["nav3_btn"],
            "https://digitalrightsfoundation.pk/cyber-harassment-helpline/",
            use_container_width=True,
        )

    st.markdown(
        f"""
        <div class="precaution-box">
            <strong>{t["precaution_strong"]}</strong> {t["precaution_rest"]}
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- Main Workspace ---
left_col, right_col = st.columns([1.0, 1.3], gap="large")

with left_col:
    st.subheader(t["sec1_header"])
    uploaded_files = st.file_uploader(
        t["upload_label"],
        type=["png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
    )
    incident_text = st.text_area(
        t["incident_label"],
        height=130,
        placeholder=t["incident_placeholder"],
    )
    analyze_clicked = st.button(t["analyze_btn"], type="primary", use_container_width=True)

with right_col:
    st.subheader(t["sec2_header"])

    if analyze_clicked:
        if not uploaded_files and not incident_text.strip():
            st.warning(t["missing_input_warn"])
        else:
            records = []
            content_parts = []

            for f in uploaded_files or []:
                raw_bytes = f.getvalue()
                digest = compute_sha256(raw_bytes)
                ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                records.append(
                    {
                        "File": f.name,
                        "SHA-256": digest[:16] + "...",
                        "UTC Time": ts,
                    }
                )
                ai_bytes, ai_mime = optimize_image_for_ai(raw_bytes)
                content_parts.append(types.Part.from_bytes(data=ai_bytes, mime_type=ai_mime))

            st.session_state.evidence_records = records

            prompt_text = f"""
Language: {selected_lang}
Incident: {incident_text.strip() or t["default_incident_prompt"]}
Files: {[r["File"] for r in records]}
Respond primarily in {selected_lang}. Keep each section concise, encouraging, and easy for non-technical users to follow.
"""
            content_parts.append(prompt_text)

            if api_key.strip():
                try:
                    with st.spinner(t["analyzing_spinner"]):
                        resp, used_model = generate_with_fallback(
                            api_key=api_key,
                            contents=content_parts,
                            config=types.GenerateContentConfig(
                                system_instruction=SYSTEM_INSTRUCTION,
                                temperature=0.3,
                                max_output_tokens=1100,
                            ),
                        )
                    result_text = resp.text or "No response generated."
                    st.session_state.analysis_result = result_text
                    st.session_state.used_model_name = used_model
                    st.session_state.context_summary = (
                        f"Incident: {incident_text.strip()}\n"
                        f"Files: {[r['File'] for r in records]}\n"
                        f"Analysis:\n{result_text}"
                    )
                    st.session_state.follow_up_history = []
                except Exception as exc:
                    st.warning(t["offline_warning"].format(err=exc))
                    fallback_text = build_offline_fallback_report(incident_text, records, selected_lang)
                    st.session_state.analysis_result = fallback_text
                    st.session_state.used_model_name = t["offline_model_label"]
                    st.session_state.context_summary = (
                        f"Incident: {incident_text.strip()}\n"
                        f"Files: {[r['File'] for r in records]}\n"
                        f"Analysis:\n{fallback_text}"
                    )
                    st.session_state.follow_up_history = []
            else:
                st.info(t["no_key_offline_info"])
                fallback_text = build_offline_fallback_report(incident_text, records, selected_lang)
                st.session_state.analysis_result = fallback_text
                st.session_state.used_model_name = t["offline_model_label"]
                st.session_state.context_summary = (
                    f"Incident: {incident_text.strip()}\n"
                    f"Files: {[r['File'] for r in records]}\n"
                    f"Analysis:\n{fallback_text}"
                )
                st.session_state.follow_up_history = []

    if st.session_state.evidence_records:
        st.dataframe(st.session_state.evidence_records, use_container_width=True, hide_index=True)

    if st.session_state.analysis_result:
        st.markdown(st.session_state.analysis_result)
        if st.session_state.used_model_name:
            st.caption(t["generated_using"].format(model=st.session_state.used_model_name))

        d_col1, d_col2 = st.columns(2)
        with d_col1:
            st.download_button(
                t["download_btn"],
                data=st.session_state.analysis_result,
                file_name="muhafizai_report.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with d_col2:
            st.link_button(
                t["proceed_nccia_btn"],
                "https://complaint.nccia.gov.pk",
                use_container_width=True,
            )
    elif not analyze_clicked:
        st.info(t["idle_info"])

# --- Interactive Follow-Up Section ---
st.divider()
st.subheader(t["sec3_header"])

b1, b2, b3 = st.columns(3)
if b1.button(t["q_formal_btn"], use_container_width=True):
    st.session_state.pending_question = t["q_formal_prompt"]
if b2.button(t["q_steps_btn"], use_container_width=True):
    st.session_state.pending_question = t["q_steps_prompt"]
if b3.button(t["q_safety_btn"], use_container_width=True):
    st.session_state.pending_question = t["q_safety_prompt"]

follow_up_input = st.text_input(
    t["followup_input_label"],
    value=st.session_state.pending_question,
    placeholder=t["followup_placeholder"],
)

if st.button(t["send_followup_btn"], use_container_width=True):
    if not api_key.strip():
        st.error(t["no_key_followup_err"])
    elif not follow_up_input.strip():
        st.warning(t["empty_q_warn"])
    else:
        st.session_state.pending_question = ""
        fu_prompt = f"""
Language: {selected_lang}
Context:
{st.session_state.context_summary or "Cyber harassment & PECA support in Pakistan."}

Question: {follow_up_input.strip()}
Respond primarily in {selected_lang}. Answer clearly and concisely, then give 2 short follow-up suggestions.
"""
        try:
            with st.spinner(t["followup_spinner"]):
                fu_resp, _ = generate_with_fallback(
                    api_key=api_key,
                    contents=fu_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.35,
                        max_output_tokens=650,
                    ),
                )
            fu_text = fu_resp.text or "No follow-up answer generated."
            st.session_state.follow_up_history.append((follow_up_input.strip(), fu_text))
        except Exception as exc:
            st.error(t["followup_err"].format(err=exc))

for q, a in st.session_state.follow_up_history:
    with st.chat_message("user"):
        st.write(q)
    with st.chat_message("assistant"):
        st.markdown(a)
