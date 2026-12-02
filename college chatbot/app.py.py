
import re
from html.parser import HTMLParser
from urllib.parse import urljoin

import requests
import streamlit as st

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="AI College Assistant",
    page_icon="🎓",
    layout="wide"
)

COLLEGE_NAME = "N.E.S. Ratnam College of Arts, Science & Commerce"
COLLEGE_WEBSITE = "https://ratnamcollege.edu.in/"
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:latest"

# ---------------- OFFICIAL LOGO ----------------

class LogoParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.logo_urls = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "img":
            return

        attrs = dict(attrs)
        description = " ".join([
            attrs.get("alt", ""),
            attrs.get("class", ""),
            attrs.get("id", ""),
            attrs.get("src", "")
        ]).lower()

        src = attrs.get("src") or attrs.get("data-src")
        if src and "logo" in description:
            self.logo_urls.append(src)

@st.cache_data(ttl=3600, show_spinner=False)
def get_college_logo():
    return "https://ratnamcollege.edu.in/ratnamlogo.png"




# ---------------- COLLEGE INFORMATION ----------------

COLLEGE_INFO = """
College: N.E.S. Ratnam College of Arts, Science & Commerce.
Location: NES Complex, Bhandup, Mumbai - 400078.
Official website: https://ratnamcollege.edu.in/

The college offers programmes in Arts, Science and Commerce.
Programmes include B.A., B.Com., B.Sc., B.Sc. Computer Science,
B.Sc. Information Technology, BMS, BAF, BBI, M.Sc. and M.Com.

ATKT means Allowed To Keep Terms. Students should check the
latest official college notices for examination dates, eligibility
and ATKT rules.

Never invent college fees, dates, admission rules, results,
phone numbers or other official information.
If information is not available, ask the student to check the
official college website or contact the college office.
"""

# User-provided fee figures for academic year 2026-27.
# These figures have not been independently verified.

COURSE_FEES = {
    "B.Sc Computer Science": 86580,
    "B.Sc Chemistry": 21180,
    "B.Sc Physics": 21180,
    "B.Sc Information Technology": 73390,
    "B.Sc Botany": 21180,
    "B.Sc Mathematics and Statistics": 21180,
    "B.Sc Zoology": 21180,
    "B.A.": 17577,
    "B.Com": 17577,
    "BAF": 53580,
    "BBI": 56580,
    "BMS": 50223,
    "M.Sc Analytical Chemistry": 83160,
    "M.Sc Physics": 56660,
    "M.Com": 28300,
    "Ph.D. Physics": 125550,
    "Ph.D. Botany": 126090,
    "Ph.D. Commerce": 56265,
}

CERTIFICATE_FEES = "₹2,750 to ₹12,600"


# ---------------- DESIGN ----------------

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #f5f3ff 0%, #ffffff 55%, #eff6ff 100%);
    }

    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #4c1d95;
        margin-bottom: 4px;
    }

    .subtitle {
        font-size: 15px;
        color: #5b6475;
    }

    .hero {
        padding: 25px;
        border-radius: 22px;
        background: linear-gradient(120deg, #4c1d95, #7c3aed, #2563eb);
        color: white;
        margin-bottom: 20px;
    }

    .hero h2 {
        color: white;
        margin: 0;
    }

    .hero p {
        color: #f3e8ff;
        margin-bottom: 0;
    }

    .info-card {
        background: white;
        padding: 18px;
        border-radius: 16px;
        border: 1px solid #e5e7eb;
        margin-bottom: 12px;
    }

    div.stButton > button {
        border-radius: 12px;
        border: 1px solid #ddd6fe;
        min-height: 42px;
    }

    [data-testid="stChatMessage"] {
        border-radius: 14px;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------
    
    
with st.sidebar:
    st.image(
        "https://ratnamcollege.edu.in/ratnamlogo.png",
        width=150
    )
 
    

    
# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h2>🎓 AI College Assistant</h2>
    <p>Your digital helper for college courses, fees, admissions,
    examinations and ATKT-related questions.</p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    f'<div class="main-title">{COLLEGE_NAME}</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">📍 NES Complex, Bhandup, Mumbai - 400078</div>',
    unsafe_allow_html=True
)

st.write("")


# ---------------- QUICK INFORMATION CARDS ----------------

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="info-card">
        <h3>📚 Courses</h3>
        <p>Explore Arts, Science and Commerce programmes.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="info-card">
        <h3>💰 Fees</h3>
        <p>View available course fee information.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="info-card">
        <h3>📝 ATKT & Exams</h3>
        <p>Understand common examination terms.</p>
    </div>
    """, unsafe_allow_html=True)


# ---------------- FEE ANSWERS ----------------

def get_fee_answer(question):
    q = question.lower().replace(".", " ")
    q = re.sub(r"\s+", " ", q)

    if not any(word in q for word in [
        "fee", "fees", "cost", "charges", "फीस", "फी"
    ]):
        return None

    matches = []

    aliases = {
        "B.Sc Computer Science": [
            "computer science", "bsc cs", "b.sc cs", "bsc computer"
        ],
        "B.Sc Information Technology": [
            "information technology", "bsc it", "b.sc it"
        ],
        "B.Sc Chemistry": ["bsc chemistry", "b.sc chemistry"],
        "B.Sc Physics": ["bsc physics", "b.sc physics"],
        "B.Sc Botany": ["bsc botany", "b.sc botany"],
        "B.Sc Mathematics and Statistics": [
            "mathematics and statistics", "maths and statistics"
        ],
        "B.Sc Zoology": ["bsc zoology", "b.sc zoology"],
        "B.A.": ["b.a.", "ba course", "ba fees", "arts course"],
        "B.Com": ["b.com", "bcom", "commerce general"],
        "BAF": ["baf", "accounting and finance"],
        "BBI": ["bbi", "banking and insurance"],
        "BMS": ["bms", "management studies"],
        "M.Sc Analytical Chemistry": [
            "msc analytical chemistry", "m.sc analytical chemistry"
        ],
        "M.Sc Physics": ["msc physics", "m.sc physics"],
        "M.Com": ["mcom", "m.com", "master of commerce"],
        "Ph.D. Physics": ["phd physics", "ph.d physics"],
        "Ph.D. Botany": ["phd botany", "ph.d botany"],
        "Ph.D. Commerce": ["phd commerce", "ph.d commerce"],
    }

    for course, terms in aliases.items():
        if any(term in q for term in terms):
            matches.append(course)

    if matches:
        lines = [
            f"**{course}: ₹{COURSE_FEES[course]:,}**"
            for course in matches
        ]
        return (
            "The fee figure you previously provided for 2026-27 is:\n\n"
            + "\n\n".join(lines)
            + "\n\n*Please confirm the amount with the college office; "
              "this figure has not been independently verified.*"
        )

    if "certificate" in q:
        return (
            f"The certificate course fee range you provided is "
            f"{CERTIFICATE_FEES}. Please confirm the fee for the "
            "specific certificate course with the college."
        )

    fee_list = "\n".join(
        f"- **{course}: ₹{fee:,}**"
        for course, fee in COURSE_FEES.items()
    )

    return (
        "Here are the course fee figures you provided for 2026-27:\n\n"
        + fee_list
        + "\n\n*These figures have not been independently verified. "
          "Please confirm the applicable fee with the college office.*"
    )


# ---------------- AI CHAT FUNCTION ----------------

SYSTEM_PROMPT = f"""
You are the AI College Assistant for {COLLEGE_NAME}.

Answer students politely in simple English, Hindi or Hinglish,
depending on the language they use.

College information:
{COLLEGE_INFO}

Rules:
1. Give clear, useful and easy-to-understand answers.
2. Do not make up official information.
3. For current timetables, admissions, exam dates and results,
   direct students to official notices if the answer is not known.
4. If a question is unrelated to college, politely guide the
   student back to college-related help.
5. Never claim that information has been officially verified
   unless it actually has been verified.
"""


def get_ai_answer():
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    for item in st.session_state.messages[-12:]:
        messages.append({
            "role": item["role"],
            "content": item["content"]
        })

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()
    data = response.json()
    return data["message"]["content"]


# ---------------- CHAT HISTORY ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown("### 💬 Ask Your Question")

if not st.session_state.messages:
    st.info(
        "Hello! 👋 Ask me about college courses, fees, admissions, "
        "examinations or ATKT."
    )

for message in st.session_state.messages:
    with st.chat_message(
        "user" if message["role"] == "user" else "assistant"
    ):
        st.markdown(message["content"])


# ---------------- QUICK QUESTIONS ----------------

st.markdown("#### ⚡ Quick Questions")

faq_col1, faq_col2, faq_col3 = st.columns(3)

selected_question = None

with faq_col1:
    if st.button("📚 Courses", use_container_width=True):
        selected_question = "Which courses are available in the college?"

with faq_col2:
    if st.button("💰 Course Fees", use_container_width=True):
        selected_question = "Tell me the available course fee details."

with faq_col3:
    if st.button("📝 What is ATKT?", use_container_width=True):
        selected_question = "Explain ATKT in simple words."


faq_col4, faq_col5, faq_col6 = st.columns(3)

with faq_col4:
    if st.button("🎓 Admissions", use_container_width=True):
        selected_question = (
            "How can I find the latest college admission information?"
        )

with faq_col5:
    if st.button("📅 Exam Timetable", use_container_width=True):
        selected_question = (
            "Where can I check the latest college examination timetable?"
        )

with faq_col6:
    if st.button("📍 College Location", use_container_width=True):
        selected_question = "Where is Ratnam College located?"


# ---------------- QUESTION INPUT ----------------

typed_question = st.chat_input("Type your question here...")

question = typed_question or selected_question

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    fee_answer = get_fee_answer(question)

    if fee_answer:
        answer = fee_answer
    else:
        try:
            with st.spinner("🤖 Thinking..."):
                answer = get_ai_answer()

        except requests.exceptions.ConnectionError:
            answer = (
                "⚠️ I cannot connect to Ollama right now.\n\n"
                "Please open Command Prompt and run:\n\n"
                "`ollama run llama3.2:latest`\n\n"
                "Keep Ollama running, then try your question again."
            )

        except requests.exceptions.Timeout:
            answer = (
                "⏳ The response took too long. Please check that "
                "Ollama is running and try again."
            )

        except Exception as error:
            answer = (
                "⚠️ Something went wrong while getting the answer.\n\n"
                "Please check Ollama and try again.\n\n"
                f"Technical detail: {str(error)[:250]}"
            )

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    with st.chat_message("assistant"):
        st.markdown(answer)
